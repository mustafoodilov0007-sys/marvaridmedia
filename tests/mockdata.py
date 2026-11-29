"""Dizayn tekshiruvi uchun demo ma'lumot: soxta posterlar bilan sayt serveri (haqiqiy Telegram/TMDB kerak emas)."""
import io, colorsys, hashlib
from PIL import Image, ImageDraw, ImageFont
from tests.harness import WebServer, add_movie, cleanup, make_app

def poster_img(key, w=500, h=750):
    hue = int(hashlib.md5(key.encode()).hexdigest()[:4], 16) % 360 / 360
    img = Image.new("RGB", (w, h))
    px = img.load()
    c1 = colorsys.hls_to_rgb(hue, .38, .6); c2 = colorsys.hls_to_rgb((hue + .08) % 1, .12, .5)
    for y in range(h):
        t = y / h
        col = tuple(int(255 * (c1[i] * (1 - t) + c2[i] * t)) for i in range(3))
        for x in range(w):
            px[x, y] = col
    d = ImageDraw.Draw(img)
    d.ellipse((w * .15, h * .18, w * .85, h * .62), fill=tuple(int(255 * v) for v in colorsys.hls_to_rgb(hue, .7, .5)))
    d.rectangle((0, h * .72, w, h), fill=(10, 8, 6))
    try: f = ImageFont.truetype("app/assets/interdisplay-bold.otf", 46)
    except Exception: f = None
    d.text((30, h * .78), key.split("/")[-1][:18], fill=(250, 240, 220), font=f)
    b = io.BytesIO(); img.save(b, "JPEG", quality=85); return b.getvalue()

def make():
    app = make_app(admins="1")
    app.bot.call = lambda m, p=None, **k: {"file_path": "p/" + str((p or {}).get("file_id", "x"))}
    app.bot.download_file = lambda path: poster_img(path)
    db = app.db
    rows = [("Avatar: Suv yo'li", "movie", False, 2022), ("Shrek 2", "cartoon", False, 2004), ("Qasoskorlar", "movie", True, 2019),
            ("Yulduzlar jangi", "serial", False, 2021), ("Sehrli qirollik", "cartoon", False, 2017), ("Temir odam", "movie", True, 2008),
            ("Qorong'u ritsar", "movie", False, 2008), ("Qirollik o'yini", "serial", True, 2011), ("Zangori okean", "movie", False, 2020),
            ("Oltin vodiy", "serial", False, 2023), ("Mushuk va sichqon", "cartoon", False, 2012), ("Tungi shahar", "movie", False, 2024)]
    ids = []
    for i, (t, cat, prem, yr) in enumerate(rows):
        mid = add_movie(app, 101 + i, t, cat=cat, premium=prem, poster=f"{t}", desc="Bu film haqida qisqacha tavsif: sarguzasht, do'stlik va ulkan okean tubidagi sir. " * 3)
        db.x("UPDATE movies SET age=?, year=?, genres=?, country=?, lang=?, quality=?, duration=?, views=? WHERE id=?",
             (6 + 2 * (i % 5), yr, ",action,drama,", "AQSH", "O'zbek tilida", "1080p", 7200 + i * 300, 900 - i * 40, mid))
        ids.append(mid)
        if cat == "serial":
            for k in range(11):
                db.add_part(mid, f"F{101+i}_{k}", "video", 1 if k < 6 else 2)
    db.rate(5, ids[0], 1)
    return app, ids
