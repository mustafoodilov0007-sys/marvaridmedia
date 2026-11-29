"""Kino sahifasi chekka holatlari (brauzerda): tavsifsiz, postersiz, uzun tavsif/sarlavha, serial, premium, bo'sh meta.
Har biri telefon (390) va kompyuter (1366) o'lchamida, qorong'i va yorug' mavzuda JS xatosiz va gorizontal siljishsiz ochilishi,
sarlavha esa ko'rinishi shart.

Sabab: tavsifsiz kino kompyuterda `appendChild(null)` xatosi bergan edi, chunki test ma'lumotlarida tavsif doim bor edi.
Playwright yoki Chromium bo'lmasa testlar o'tkazib yuboriladi."""
import unittest

try:
    from playwright.sync_api import sync_playwright
except Exception:  # pragma: no cover
    sync_playwright = None

from tests.harness import WebServer, add_movie, cleanup, make_app

# (nom, add_movie parametrlari, serialmi). Yil/janr/davlat/sifat bu yerda doim bo'sh — «bo'sh meta» holati ham tekshiriladi.
CASES = [
    ("tavsifsiz", {"desc": ""}, False),
    ("postersiz", {"poster": None}, False),
    ("tavsifsiz+postersiz multfilm", {"desc": "", "poster": None, "cat": "cartoon"}, False),
    ("uzun tavsif", {"desc": "Juda uzun tavsif matni. " * 60}, False),
    ("uzun sarlavha", {"title": "Uzun sarlavha " * 12}, False),
    ("serial", {"cat": "serial"}, True),
    ("premium (qulflangan)", {"premium": True}, False),
]
SIZES = ((390, "tel"), (1366, "kompyuter"))
THEMES = ("dark", "light")


@unittest.skipIf(sync_playwright is None, "playwright o'rnatilmagan")
class MovieEdgeCaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = make_app(admins="1")
        cls.codes = []
        for i, (name, kw, serial) in enumerate(CASES):
            kw = dict(kw)
            code = 301 + i
            mid = add_movie(cls.app, code, kw.pop("title", f"Holat {i + 1}"), **kw)
            if serial:
                for k in range(3):
                    cls.app.db.add_part(mid, f"S{code}_{k}", "video", 1)
            cls.codes.append((name, code))
        cls.web = WebServer(cls.app)
        cls.pw = sync_playwright().start()
        try:
            cls.br = cls.pw.chromium.launch()
        except Exception as e:  # Chromium yo'q
            cls.pw.stop()
            cleanup(cls.app)
            raise unittest.SkipTest(f"Chromium ishga tushmadi: {e}")

    @classmethod
    def tearDownClass(cls):
        cls.br.close()
        cls.pw.stop()
        cleanup(cls.app)

    def _page(self, theme, width):
        ctx = self.br.new_context(viewport={"width": width, "height": 800}, color_scheme=theme, reduced_motion="reduce")
        ctx.add_init_script(f"try{{localStorage.setItem('theme','{theme}')}}catch(e){{}}")
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(self.web.base) else r.abort())
        pg = ctx.new_page()
        pg.errors = []
        pg.on("pageerror", lambda e: pg.errors.append(str(e)))
        pg.on("console", lambda m: m.type == "error" and not m.text.startswith("Failed to load resource")
              and pg.errors.append(m.text))
        self.addCleanup(ctx.close)
        return pg

    def test_movie_page_survives_missing_data(self):
        for theme in THEMES:
            for width, size_name in SIZES:
                pg = self._page(theme, width)
                for name, code in self.codes:
                    label = f"{theme}/{size_name}/{name}"
                    pg.errors.clear()
                    pg.goto(self.web.base + f"/kino/{code}", wait_until="load")
                    pg.evaluate("var w=document.getElementById('welcome');w&&w.click()")   # kirish animatsiyasini o'tkazib yuborish
                    pg.wait_for_timeout(900)
                    self.assertEqual(pg.errors, [], f"{label}: JS xatosi")
                    self.assertEqual(pg.locator("h1.mp-title").count(), 1, f"{label}: sarlavha chizilmadi")
                    over = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    self.assertLessEqual(over, 1, f"{label}: gorizontal siljish +{over}px")


if __name__ == "__main__":
    unittest.main()
