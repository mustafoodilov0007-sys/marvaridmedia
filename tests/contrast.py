"""Matn kontrastini tekshirish (WCAG AA): ko'rinadigan matnli elementlar rangi va ularning haqiqiy foni solishtiriladi.
Rasm/gradient ustidagi matn hisoblanmaydi (fon rangini aniqlab bo'lmaydi) — bunday elementlar o'tkazib yuboriladi.
Ishga tushirish:  python -m tests.contrast [dark|light]"""
from __future__ import annotations

import sys

from tests.harness import WebServer, cleanup, make_app
from tests.shots import PAGES, seed

JS = r"""
() => {
  const parse = c => { const cm = c.match(/color\(srgb ([^)]+)\)/); if (cm) { const p = cm[1].split(/[ \/]+/).filter(Boolean).map(Number); return {r:p[0]*255,g:p[1]*255,b:p[2]*255,a:p.length>3?p[3]:1}; } const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}; };
  const lum = c => { const f = v => { v/=255; return v<=.03928 ? v/12.92 : Math.pow((v+.055)/1.055,2.4); }; return .2126*f(c.r)+.7152*f(c.g)+.0722*f(c.b); };
  const over = (top, bot) => ({r: top.r*top.a+bot.r*(1-top.a), g: top.g*top.a+bot.g*(1-top.a), b: top.b*top.a+bot.b*(1-top.a), a: 1});
  const bgOf = el => { let layers = []; for (let e = el; e; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.backgroundImage !== 'none') return null; const c = parse(cs.backgroundColor); if (c && c.a > 0) { layers.push(c); if (c.a >= .99) break; } } let base = {r:255,g:255,b:255,a:1}; if (!layers.length || layers[layers.length-1].a < .99) { const b = parse(getComputedStyle(document.body).backgroundColor); if (b && b.a>.5) base = b; } for (let i = layers.length-1; i >= 0; i--) base = over(layers[i], base); return base; };
  const out = [], seen = new Set();
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) {
    const t = w.currentNode; if (!t.textContent.trim()) continue; const el = t.parentElement; if (!el || seen.has(el)) continue; seen.add(el);
    if (el.closest('[aria-hidden="true"]')) continue;      // dekorativ (masalan Top 10 konturli raqamlari): yordamchi texnologiyaga ko'rinmaydi, kontur o'zi yuqori kontrastli
    const r = el.getBoundingClientRect(); if (r.width < 4 || r.height < 4) continue; const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity === 0) continue;
    let op = 1; for (let e = el; e; e = e.parentElement) op *= +getComputedStyle(e).opacity; if (op < .5) continue;
    const bg = bgOf(el); if (!bg) continue; const fg0 = parse(cs.color); if (!fg0) continue; const fg = over({...fg0, a: fg0.a*op}, bg);
    const L1 = lum(fg), L2 = lum(bg), ratio = (Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05);
    const size = parseFloat(cs.fontSize), bold = +cs.fontWeight >= 700, large = size >= 24 || (size >= 18.66 && bold);
    if (ratio < (large ? 3 : 4.5)) out.push({sel: el.tagName.toLowerCase()+(el.className&&typeof el.className=='string'?'.'+el.className.trim().split(/\s+/).slice(0,2).join('.'):''), text: t.textContent.trim().slice(0,28), ratio: +ratio.toFixed(2), fg: cs.color, size});
  }
  return out;
}
"""


def run(theme: str = "light") -> list:
    from playwright.sync_api import sync_playwright
    app = make_app(admins="1")
    seed(app)
    web = WebServer(app)
    bad: list = []
    with sync_playwright() as p:
        br = p.chromium.launch()
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
        ctx.add_init_script(f"try{{localStorage.setItem('theme','{theme}')}}catch(e){{}}")
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(web.base) else r.abort())
        pg = ctx.new_page()
        for name, path in PAGES:
            pg.goto(web.base + path, wait_until="load")
            pg.evaluate("var w=document.getElementById('welcome');w&&w.click()")
            pg.wait_for_timeout(2000)
            for x in pg.evaluate(JS):
                x["page"] = name
                bad.append(x)
        br.close()
    cleanup(app)
    return bad


if __name__ == "__main__":
    res = run(sys.argv[1] if len(sys.argv) > 1 else "light")
    uniq = {}
    for x in res:
        uniq.setdefault((x["sel"], x["fg"]), x)
    for x in sorted(uniq.values(), key=lambda v: v["ratio"]):
        print(f'{x["ratio"]:5.2f}  {x["page"]:12s} {x["sel"][:40]:40s} {x["fg"]:24s} {x["size"]}px  «{x["text"]}»')
    print(f"jami: {len(uniq)} ta boshqacha element")
