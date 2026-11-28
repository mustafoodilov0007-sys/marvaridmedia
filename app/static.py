"""Sayt fayllarini (CSS/JS) yig'ish: bo'laklar `_order.txt` ro'yxati tartibida birlashtiriladi, CSS yengil siqiladi,
versiya (?v=) — mazmun xeshi: fayl o'zgarsa brauzer yangisini oladi. Fayl nomidagi raqamlarga tayanilmaydi — tartib faqat shu ro'yxatda."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

WEB_DIR = Path(__file__).resolve().parent / "web"

# nom -> (papka, tur, "css" bo'lsa siqiladi). "i18n.js" — bitta fayl.
ASSETS = {
    "app.css": ("css", "text/css; charset=utf-8"),
    "app.js": ("js/app", "text/javascript; charset=utf-8"),
    "i18n.js": ("js", "text/javascript; charset=utf-8"),
}
_cache: dict = {}


def manifest(folder: Path) -> list[Path]:
    """`_order.txt` dagi fayllar (izoh va bo'sh qatorlarsiz). Ro'yxatda yo'q yoki diskda yo'q fayl — xato (tartib adashmasligi uchun)."""
    lines = [x.strip() for x in (folder / "_order.txt").read_text(encoding="utf-8").splitlines()]
    files = [folder / x for x in lines if x and not x.startswith("#")]
    missing = [str(f.relative_to(folder)) for f in files if not f.is_file()]
    if missing:
        raise FileNotFoundError(f"{folder.name}/_order.txt: fayl topilmadi: {', '.join(missing)}")
    return files


_STR = re.compile(r'("(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')')


def minify_css(src: str) -> str:
    """Xavfsiz siqish: izohlar olib tashlanadi, bo'shliqlar qisqartiriladi. Qator ichidagi matn ("...") va url(...) tegmaydi;
    calc() ichidagi + - atrofidagi bo'shliqlar saqlanadi."""
    keep: list[str] = []

    def stash(m):
        keep.append(m.group(0))
        return f"\x00{len(keep) - 1}\x00"

    s = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    s = _STR.sub(stash, s)
    s = re.sub(r"url\([^)]*\)", stash, s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s*([{};,])\s*", r"\1", s)            # { } ; , atrofidagi bo'shliq ortiqcha
    s = re.sub(r"\s*>\s*", ">", s)                      # a > b  ->  a>b ('+', '-' va ':' atrofiga tegmaymiz: calc() va `a :hover` ma'nosi o'zgarmasin)
    s = s.replace(";}", "}")
    while "\x00" in s:                                   # url(...) ichida qo'shtirnoqli matn bo'lsa — ichma-ich tiklanadi
        s = re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], s)
    return s.strip() + "\n"


def web_asset(name: str):
    """(bayt, mazmun turi, versiya) yoki None. Fayllar o'zgarsa (mtime) avtomatik qayta yig'iladi."""
    spec = ASSETS.get(name)
    if not spec:
        return None
    folder, ctype = spec
    if name == "i18n.js":
        files = [WEB_DIR / folder / "i18n.js"]
    else:
        files = manifest(WEB_DIR / folder) + [WEB_DIR / folder / "_order.txt"]
    key = tuple((f.name, f.stat().st_mtime_ns) for f in files)
    hit = _cache.get(name)
    if hit and hit[0] == key:
        return hit[1]
    parts = [f.read_text(encoding="utf-8") for f in files if f.suffix != ".txt"]
    text = "\n".join(parts)
    if name == "app.css":
        text = minify_css(text)
    body = text.encode("utf-8")
    res = (body, ctype, hashlib.sha1(body).hexdigest()[:10])
    _cache[name] = (key, res)
    return res
