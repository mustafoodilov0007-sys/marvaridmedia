"""Sayt skrinshotlari: asosiy sahifalar × (qorong'i/yorug') × (telefon/kompyuter).
Ishga tushirish:  python -m tests.shots <papka>   — PNG fayllar va hisobot (konsol xatolari, gorizontal siljish) chiqadi.
Dizaynni o'zgartirishdan oldin va keyin ishga tushirib, papkalarni solishtiring (python -m tests.shots_diff eski yangi)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from tests.harness import WebServer, add_movie, cleanup, make_app

PAGES = [("home", "/"), ("kinolar", "/kinolar"), ("kino", "/kino/101"), ("kolleksiyalar", "/kolleksiyalar"),
         ("tv", "/?v=tv"), ("qidiruv", "/?v=search"), ("login", "/?v=login"), ("profil", "/?v=profile"), ("yordam", "/?v=support")]
VIEWPORTS = {"tel": {"width": 390, "height": 844}, "pc": {"width": 1366, "height": 800}}


def seed(app):
    db = app.db
    ids = []
    for i, (t, cat, prem) in enumerate([("Avatar Suv yo'li", "movie", False), ("Shrek 2", "cartoon", False), ("Qasoskorlar", "movie", True),
                                         ("Yulduzlar jangi", "serial", False), ("Sehrli qirollik", "cartoon", False), ("Temir odam", "movie", True)]):
        ids.append(add_movie(app, 101 + i, t, cat=cat, premium=prem))
        db.x("UPDATE movies SET age=?, year=?, genres=? WHERE id=?", (6 + 3 * i, 2015 + i, ",action,drama,", ids[-1]))
    db.rate(5, ids[0], 1)
    return ids


def run(out: Path, themes=("dark", "light")) -> dict:
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True, exist_ok=True)
    app = make_app(admins="1")
    seed(app)
    web = WebServer(app)
    report = {"errors": [], "overflow": [], "shots": 0}
    with sync_playwright() as p:
        br = p.chromium.launch()
        for theme in themes:
            for vname, vp in VIEWPORTS.items():
                ctx = br.new_context(viewport=vp, reduced_motion="reduce", color_scheme=theme)
                ctx.add_init_script(f"try{{localStorage.setItem('theme','{theme}');localStorage.setItem('welcomed','1');localStorage.setItem('welcome','1')}}catch(e){{}}")
                ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(web.base) else r.abort())
                pg = ctx.new_page()
                pg.on("pageerror", lambda e, n=f"{theme}-{vname}": report["errors"].append(f"{n}: {e}"))
                pg.on("console", lambda m, n=f"{theme}-{vname}": m.type == "error" and not m.text.startswith("Failed to load resource") and report["errors"].append(f"{n}: console: {m.text[:120]}"))
                for name, path in PAGES:
                    pg.goto(web.base + path, wait_until="load")
                    pg.evaluate("var w=document.getElementById('welcome');w&&w.click()")     # kirish animatsiyasini o'tkazib yuborish
                    pg.wait_for_timeout(2200)
                    pg.evaluate(f"document.documentElement.setAttribute('data-theme','{theme}')")
                    pg.wait_for_timeout(500)
                    sw = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    if sw > 1:
                        report["overflow"].append(f"{theme}-{vname}-{name}: +{sw}px")
                    pg.screenshot(path=str(out / f"{theme}-{vname}-{name}.png"))
                    report["shots"] += 1
                ctx.close()
        br.close()
    cleanup(app)
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    return report


if __name__ == "__main__":
    r = run(Path(sys.argv[1] if len(sys.argv) > 1 else "shots"))
    print(json.dumps(r, ensure_ascii=False, indent=1))
