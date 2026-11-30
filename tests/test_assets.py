"""Sayt fayllari (CSS/JS) tuzilmasi va dizayn qoidalari — brauzersiz, tez tekshiruvlar."""
import re
import unittest
from pathlib import Path

from app.static import WEB_DIR, manifest, minify_css, web_asset

CSS = WEB_DIR / "css"
JS = WEB_DIR / "js" / "app"


def _strip(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


class AssetStructureTests(unittest.TestCase):
    def test_manifest_covers_every_file(self):
        """Har bir .css/.js fayl `_order.txt` da bo'lishi shart (aks holda u saytga qo'shilmay qoladi)."""
        for folder, ext in ((CSS, ".css"), (JS, ".js")):
            listed = {str(f.relative_to(folder)).replace("\\", "/") for f in manifest(folder)}
            on_disk = {str(f.relative_to(folder)).replace("\\", "/") for f in folder.rglob(f"*{ext}")}
            self.assertEqual(listed, on_disk, f"{folder.name}/_order.txt fayllar bilan mos emas")

    def test_no_numbered_filenames(self):
        """Tartib faqat `_order.txt` da: fayl nomlarida 94-.. / 99-zzz kabi raqam-qatlam bo'lmasin."""
        bad = [p.name for p in list(CSS.rglob("*.css")) + list(JS.rglob("*.js")) if re.match(r"^\d{2}-", p.name) or "zzz" in p.name]
        self.assertEqual(bad, [])

    def test_build_is_valid_and_smaller(self):
        raw = "\n".join(f.read_text(encoding="utf-8") for f in manifest(CSS))
        body, ctype, ver = web_asset("app.css")
        self.assertLess(len(body), len(raw.encode()) * 0.85)
        self.assertEqual(body.decode().count("{"), body.decode().count("}"), "CSS qavslari mos emas")
        self.assertRegex(ver, r"^[0-9a-f]{10}$")

    def test_minifier_keeps_strings_urls_and_calc(self):
        out = minify_css('a  >  b { content: "a  b;  c"; width: calc(100% - 4px); background: url(data:image/svg+xml;utf8,<svg  x="1"/>) }\n/* x */ .p :hover { color: red; }')
        self.assertIn('"a  b;  c"', out)
        self.assertIn("calc(100% - 4px)", out)
        self.assertIn('<svg  x="1"/>', out)
        self.assertIn(".p :hover{color: red}", out)


class DesignRuleTests(unittest.TestCase):
    """Dizayn tizimi qoidalari: rang tokenlarda, bitta shrift oilasi, qatlam-qatlam !important yo'q."""

    def _files(self):
        return [f for f in manifest(CSS)]

    def test_colors_live_in_tokens(self):
        """tokens.css dan tashqarida #hex rang yozilmaydi (faqat oq/qora). Yangi rang kerak bo'lsa — token qo'shing."""
        ok = {"#fff", "#ffffff", "#000", "#000000"}
        bad = []
        for f in self._files():
            if f.name == "tokens.css":
                continue
            css = re.sub(r"url\([^)]*\)|\"[^\"]*\"", "", _strip(f.read_text(encoding="utf-8")))
            for m in re.finditer(r"(?<![\w&])#[0-9a-fA-F]{3,8}\b", css):
                # selektordagi #id (masalan #view, #welcome) rang emas: faqat 3/4/6/8 raqamli, harf-raqamli hex qiymatlar
                if m.group(0).lower() not in ok and len(m.group(0)) in (4, 5, 7, 9) and re.fullmatch(r"#[0-9a-fA-F]+", m.group(0)) and not re.search(r"[g-zG-Z]", m.group(0)):
                    bad.append(f"{f.name}: {m.group(0)}")
        self.assertEqual(bad, [], "tokens.css dan tashqarida rang yozilgan")

    def test_no_gold_rgba_outside_tokens(self):
        """Oltin rangning rgba() ko'rinishi ham tokenlar orqali: color-mix(in srgb, var(--gold-fill) N%, transparent)."""
        gold = re.compile(r"rgba\(\s*(246|233|226|232|217|248|241)\s*,\s*(183|196|180|193|169|208|207|150)\s*,")
        bad = [f.name for f in self._files() if f.name != "tokens.css" and gold.search(_strip(f.read_text(encoding="utf-8")))]
        self.assertEqual(bad, [])

    def test_single_font_family(self):
        """Faqat Inter (matn) va Cinzel (logo); Poppins va boshqa oilalar yo'q."""
        css = "\n".join(_strip(f.read_text(encoding="utf-8")) for f in self._files())
        self.assertNotIn("Poppins", css)
        fam = set(re.findall(r'font-family:\s*"([^"]+)"', css))
        self.assertLessEqual(fam, {"Inter", "Cinzel"})
        self.assertFalse(list((WEB_DIR / "fonts").glob("poppins*")), "Poppins fayllari o'chirilishi kerak")
        self.assertNotIn("poppins", (WEB_DIR / "index.html").read_text(encoding="utf-8").lower())

    def test_important_budget(self):
        """Qatlam ustiga qatlam yozish o'rniga selektorni to'g'rilang: !important soni chegaradan oshmasin.
        Qolganlari ongli: lite rejim, «harakatni kamaytirish», tema almashishi, telefondagi backdrop-filter, .hidden, JS inline uslublari."""
        n = sum(_strip(f.read_text(encoding="utf-8")).count("!important") for f in self._files())
        self.assertLessEqual(n, 40, f"!important {n} ta (chegara 40)")

    def test_motion_in_one_file(self):
        """@keyframes faqat ruxsat etilganlar: yuklanish, spinner, progress, ekvalayzer, kirish animatsiyasi, kino oynasi."""
        allowed = {"skPulse", "spin", "ptrSpin", "eq", "epSk", "hprogT", "vin", "dockIcon", "dockLive"}
        names = set()
        for f in self._files():
            names |= set(re.findall(r"@keyframes\s+([\w-]+)", _strip(f.read_text(encoding="utf-8"))))
        extra = {n for n in names if n not in allowed and not n.startswith("w-")}
        self.assertEqual(extra, set(), "yangi animatsiya qo'shishdan oldin motion/motion.css dagi qoidalarni ko'ring")


    def test_js_bundle_has_valid_syntax(self):
        """Yig'ilgan app.js va i18n.js sintaksisi (node --check). CI'da ham, kompyuterda ham: papkalardagi 30 ta fayl tekshiriladi."""
        import shutil
        import subprocess
        import tempfile
        node = shutil.which("node")
        if not node:
            self.skipTest("node o'rnatilmagan")
        for name in ("app.js", "i18n.js"):
            body = web_asset(name)[0]
            with tempfile.NamedTemporaryFile("wb", suffix=".js", delete=False) as t:
                t.write(body)
            r = subprocess.run([node, "--check", t.name], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{name}: {r.stderr[:400]}")

    def test_touch_layer_is_last(self):
        """touch-a11y.css eng oxirida turishi shart: u bosish maydoni va eng kichik yozuv o'lchamini boshqa qatlamlardan keyin belgilaydi."""
        self.assertEqual(manifest(CSS)[-1].name, "touch-a11y.css")


if __name__ == "__main__":
    unittest.main()
