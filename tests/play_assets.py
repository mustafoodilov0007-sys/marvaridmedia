"""Google Play rasmlari: yangi dizayndan telefon skrinshotlari (1080×1920) va 1024×500 «feature graphic».
Ishga tushirish:  python -m tests.play_assets
Natija:  android/play/screenshots/*.png  va  android/play/preview.png
Diqqat: skrinshotlar demo ma'lumotdan (tests/mockdata.py: rangli soxta posterlar) olinadi. Do'konga qo'yishdan oldin
haqiqiy saytdan olingan skrinshotlar bilan almashtirish mumkin: SITE=https://... python -m tests.play_assets"""
import os, pathlib
from playwright.sync_api import sync_playwright
from tests.mockdata import WebServer, make

OUT = pathlib.Path(__file__).resolve().parent.parent / "android" / "play"
SHOTS = [("1-bosh", "/", None), ("2-kinolar", "/kinolar", None), ("3-kino-sahifasi", "/kino/101", None), ("4-seriallar", "/seriallar", None)]
FEATURE = """
document.body.className = ''; document.body.style.cssText = 'margin:0;width:1024px;height:500px;overflow:hidden;background:radial-gradient(70% 90% at 20% 30%, #3a2a0c, #0a0806 70%);display:flex;align-items:center;gap:56px;padding:0 70px;box-sizing:border-box;color:#f6efe0;font-family:Inter,sans-serif';
var em = document.querySelector('.emblem'); var svg = em ? em.innerHTML : '';
document.body.innerHTML = '<div style="width:230px;height:230px;flex:none;filter:drop-shadow(0 20px 40px rgba(246,185,59,.35))">' + svg.replace(/<svg/, '<svg style="width:100%;height:100%"') + '</div>' +
 '<div><div style="font:700 62px Cinzel,serif;letter-spacing:.08em;background:linear-gradient(180deg,#fff2c6,#f6b93b 55%,#a8731a);-webkit-background-clip:text;color:transparent">MARVARID</div>' +
 '<div style="font:600 22px Cinzel,serif;letter-spacing:.7em;color:#f6b93b;margin:6px 0 26px">MEDIA</div>' +
 '<div style="font-size:30px;font-weight:700;margin-bottom:22px">Telegramda kino, serial, multik, musiqa va TV</div>' +
 '<div style="display:flex;gap:10px;flex-wrap:wrap">' + [['Kino','#e5395c'],['Serial','#3b8bff'],['Multik','#ff9a2e'],['Musiqa','#9b6bff'],['TV','#ff4d4d']].map(function(c){return '<span style="padding:8px 18px;border-radius:99px;font-weight:800;font-size:18px;background:'+c[1]+'33;box-shadow:inset 0 0 0 1.5px '+c[1]+'99">'+c[0]+'</span>'}).join('') + '</div></div>';
"""

def main():
    site = os.environ.get("SITE", "").rstrip("/")
    srv = None
    if not site:
        app, _ = make(); srv = WebServer(app); site = srv.base
    (OUT / "screenshots").mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch()
        ctx = br.new_context(viewport={"width": 360, "height": 640}, device_scale_factor=3, is_mobile=True, has_touch=True, reduced_motion="reduce", color_scheme="dark", locale="uz-UZ")
        ctx.add_init_script("try{localStorage.setItem('theme','dark');localStorage.setItem('welcomed','1');localStorage.setItem('welcome','1')}catch(e){}")
        for name, path, _ in SHOTS:
            pg = ctx.new_page(); pg.goto(site + path, wait_until="load")
            pg.evaluate("var w=document.getElementById('welcome');w&&w.click()"); pg.wait_for_timeout(2200); pg.evaluate("document.activeElement && document.activeElement.blur()")
            pg.screenshot(path=str(OUT / "screenshots" / f"{name}.png")); pg.close()
        ctx.close()
        ctx = br.new_context(viewport={"width": 1024, "height": 500}, device_scale_factor=1, locale="uz-UZ")
        pg = ctx.new_page(); pg.goto(site + "/", wait_until="load"); pg.wait_for_timeout(1500)
        pg.evaluate(FEATURE); pg.wait_for_timeout(600)
        pg.screenshot(path=str(OUT / "preview.png")); br.close()
    print("tayyor:", OUT)

if __name__ == "__main__":
    main()
