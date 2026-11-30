"""Brauzer (Playwright) orqali dizayn tekshiruvlari: JS xatolari, gorizontal siljish, shrift, kontrast, animatsiyalar, ikonli tugmalar nomi.
Playwright yoki Chromium bo'lmasa testlar o'tkazib yuboriladi. Skrinshotlar uchun: python -m tests.shots <papka>."""
import unittest

try:
    from playwright.sync_api import sync_playwright
except Exception:  # pragma: no cover
    sync_playwright = None

from tests.contrast import JS as CONTRAST_JS
from tests.harness import WebServer, cleanup, make_app
from tests.shots import PAGES, seed

A11Y_JS = """() => { const out = [];
  document.querySelectorAll('button, a[href], [role=button]').forEach(e => {
    const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden') return;
    const txt = (e.textContent || '').trim(), lab = e.getAttribute('aria-label') || e.getAttribute('aria-labelledby');
    if (!txt && !lab && !e.querySelector('img[alt]:not([alt=""])')) out.push(e.tagName.toLowerCase() + '.' + String(e.className).split(' ').slice(0, 3).join('.')); });
  return out; }"""
ANIM_JS = "() => document.getAnimations().map(a => a.animationName || '')"
ALLOWED_ANIM = {"", "skPulse", "spin", "ptrSpin", "eq", "epSk", "hprogT", "vin", "dockIcon", "dockLive"}     # pastki menyu: faol belgi va jonli efir nuqtasi (test_assets bilan bir xil ro'yxat)
# rasm/gradient ustidagi yoki siljuvchi tabletka ustidagi matn: fonni hisoblab bo'lmaydi
CONTRAST_SKIP = ("hero-title", "agebadge", "div.meta", "tb-tab", "button.on", "slidepill", "w1", "w2")


@unittest.skipIf(sync_playwright is None, "playwright o'rnatilmagan")
class VisualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = make_app(admins="1")
        seed(cls.app)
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

    def _page(self, theme="dark", width=390, motion=False):
        ctx = self.br.new_context(viewport={"width": width, "height": 800}, color_scheme=theme, reduced_motion=None if motion else "reduce")
        ctx.add_init_script(f"try{{localStorage.setItem('theme','{theme}')}}catch(e){{}}")
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(self.web.base) else r.abort())   # tashqi saytlar (statistika, rasm) testni sekinlashtirmasin
        pg = ctx.new_page()
        pg.errors = []
        pg.on("pageerror", lambda e: pg.errors.append(str(e)))
        self.addCleanup(ctx.close)
        return pg

    def _open(self, pg, path):
        pg.goto(self.web.base + path, wait_until="load")
        pg.evaluate("var w=document.getElementById('welcome');w&&w.click()")   # kirish animatsiyasini o'tkazib yuborish
        pg.wait_for_timeout(1300)

    def test_pages_render_without_errors_or_overflow(self):
        for theme, width in (("dark", 390), ("light", 390), ("dark", 1366)):
            if True:
                pg = self._page(theme, width)
                for name, path in PAGES:
                    self._open(pg, path)
                    over = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    self.assertLessEqual(over, 1, f"{theme}/{width}/{name}: gorizontal siljish +{over}px")
                self.assertEqual(pg.errors, [], f"{theme}/{width}: JS xatosi")

    def test_body_font_is_inter(self):
        pg = self._page()
        self._open(pg, "/")
        fam = pg.evaluate("getComputedStyle(document.body).fontFamily")
        self.assertTrue(fam.startswith('Inter'), fam)
        self.assertTrue(pg.evaluate("document.fonts.check('16px Inter')"))
        self.assertFalse(pg.evaluate("[...document.fonts].some(f => /poppins/i.test(f.family))"))

    def test_accent_comes_from_tokens(self):
        """Tema almashganda oltin rang tokendan keladi (qorong'i: #f6b73c, yorug': matn uchun quyuqroq)."""
        for theme, ink in (("dark", "rgb(246, 183, 60)"), ("light", "rgb(122, 79, 4)")):
            pg = self._page(theme)
            self._open(pg, "/")
            self.assertEqual(pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--gold-fill').trim()"), "#f6b73c")
            pg.evaluate("document.body.insertAdjacentHTML('beforeend','<i id=__t style=\"color:var(--gold)\">x</i>')")
            self.assertEqual(pg.evaluate("getComputedStyle(document.getElementById('__t')).color"), ink, theme)

    def test_only_allowed_animations_run(self):
        pg = self._page(motion=True)
        for name, path in PAGES:
            self._open(pg, path)
            running = set(pg.evaluate(ANIM_JS))
            self.assertLessEqual(running, ALLOWED_ANIM, f"{name}: ruxsat etilmagan animatsiya {running - ALLOWED_ANIM}")

    def test_icon_buttons_have_labels(self):
        pg = self._page()
        for name, path in PAGES + [("shorts", "/?v=shorts"), ("musiqa", "/?v=music")]:
            self._open(pg, path)
            self.assertEqual(pg.evaluate(A11Y_JS), [], f"{name}: nomsiz ikonli tugma")

    def test_text_contrast(self):
        for theme in ("dark", "light"):
            pg = self._page(theme)
            bad = []
            for name, path in PAGES:
                self._open(pg, path)
                for x in pg.evaluate(CONTRAST_JS):
                    if x["text"].strip() in {"·", "•", "|"} or any(k in x["sel"] for k in CONTRAST_SKIP):
                        continue
                    bad.append(f'{name}: {x["sel"]} «{x["text"]}» {x["ratio"]}')
            self.assertEqual(bad, [], f"{theme}: kontrast WCAG AA dan past")


if __name__ == "__main__":
    unittest.main()
