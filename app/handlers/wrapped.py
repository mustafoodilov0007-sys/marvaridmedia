"""🎞 /yil — «Kino yilingiz»: shu yilda nechta kino ko'rgani, sevimli janrlari va unvoni bilan shaxsiy kartochka (Stories formati).
Foydalanuvchi uni do'stlariga yuboradi yoki Stories'ga qo'yadi — bepul reklama."""

from __future__ import annotations

import logging
import time
import urllib.parse
from datetime import datetime
from pathlib import Path

from .. import genres, sharecard
from ..core import Ctx, router
from ..keyboards import PRIMARY, btn, ikb
from ..telegram import InputFile, TelegramError
from ..utils import TZ, esc

log = logging.getLogger("wrapped")

COOLDOWN = 30                      # bir foydalanuvchi uchun kartochka orasidagi tanaffus (soniya): rasm yasash yengil, lekin spamdan saqlaymiz
_last: dict = {}

# eng ko'p ko'rilgan janr → «unvon» (kartochkadagi «Siz — …»)
PERSONA = {
    "comedy": "Kulgu ixlosmandi", "action": "Adrenalin ovchisi", "drama": "Dramalar donishmandi",
    "romance": "Romantik qalb", "romantic": "Romantik qalb", "horror": "Qo'rqmas jasur",
    "thriller": "Sirlar kashfiyotchisi", "crime": "Sirlar kashfiyotchisi", "criminal": "Sirlar kashfiyotchisi", "mafia": "Sirlar kashfiyotchisi",
    "fantasy": "Boshqa olamlar sayyohi", "magic": "Boshqa olamlar sayyohi", "superhero": "Boshqa olamlar sayyohi",
    "marvel": "Boshqa olamlar sayyohi", "dc": "Boshqa olamlar sayyohi", "zombie": "Boshqa olamlar sayyohi",
    "animation": "Oilaviy kino ustasi", "family": "Oilaviy kino ustasi",
    "korean": "Dorama muxlisi", "indian": "Bollivud ruhi", "turkish": "Turk seriallari muxlisi", "telenovela": "Serial ixlosmandi",
    "history": "Haqiqat izlovchi", "biography": "Haqiqat izlovchi", "docu": "Haqiqat izlovchi", "war": "Haqiqat izlovchi",
    "anime": "Anime ishqibozi", "adventure": "Sarguzasht ixlosmandi", "sport": "Sport muxlisi",
}


def persona_for(top_genres) -> str:
    return PERSONA.get(top_genres[0], "Kino ishqibozi") if top_genres else "Kino ishqibozi"


def year_start(year: int) -> int:
    return int(datetime(year, 1, 1, tzinfo=TZ).timestamp())


def _posters(app, items) -> list:
    """Top kinolarning poster rasmlari (xato bo'lsa — o'tkazib yuboriladi, kartochka posterlarsiz ham chiqadi)."""
    out = []
    try:
        from .. import webapp
        cache = Path(app.config.db_path).parent / "posters"
        for it in items:
            try:
                data = webapp.poster_bytes(app, it["id"], cache, 480)
                if data:
                    out.append(data)
            except Exception as exc:  # noqa: BLE001
                log.debug("Poster olinmadi (%s): %s", it.get("id"), exc)
    except Exception as exc:  # noqa: BLE001
        log.debug("Poster modulini yuklab bo'lmadi: %s", exc)
    return out


def _caption(year: int, st: dict, persona: str) -> str:
    gl = [genres.name(k) for k in st["genres"] if genres.name(k)]
    lines = [f"🎞 <b>{year} — kino yilingiz</b>", "",
             f"🎬 Ko'rilgan kinolar: <b>{st['watched']}</b>"]
    if st.get("hours"):
        lines.append(f"⏱ Tomosha: <b>{st['hours']:g}</b> soat")
    if gl:
        lines.append(f"💛 Sevimli janrlar: <b>{esc(', '.join(gl))}</b>")
    lines += [f"🏅 Unvoningiz: <b>{esc(persona)}</b>", "",
              "Rasmni Stories'ga qo'ying yoki «Do'stlarga ulashish» ni bosing — do'stingiz havolangiz orqali kirsa, ikkalangizga Premium sovg'a 🎁"]
    return "\n".join(lines)


def _kb(app, st: dict, uid: int):
    user = app.bot_username
    if not user:
        return None
    text = f"🎬 Men bu yil {app.brand}'da {st['watched']} ta kino ko'rdim! Sizniki qanday?"
    # havola — foydalanuvchining referal havolasi: do'sti shu orqali kirsa, ikkalasiga Premium sovg'a (handlers/user.py)
    url = "https://t.me/share/url?" + urllib.parse.urlencode({"url": f"https://t.me/{user}?start=r{uid}", "text": text})
    return ikb([btn("📤 Do'stlarga ulashish", url=url, style=PRIMARY)])


@router.command("yil", "wrapped", "yilim")
def cmd_year(ctx: Ctx) -> None:
    uid = ctx.user_id
    if not uid:
        return
    now_t = time.time()
    if now_t - _last.get(uid, 0) < COOLDOWN:
        ctx.send("⏳ Kartochka hozirgina yuborildi — yuqoridan toping yoki biroz kutib qayta yozing.")
        return
    year = datetime.now(TZ).year
    st = ctx.db.wrapped(uid, year_start(year))
    if not st["watched"]:
        ctx.send(f"🎬 {year}-yilda hali kino ko'rmagansiz. Kino kodini yuboring yoki nomini yozing — "
                 "keyin shu yerda o'zingizning kartochkangiz paydo bo'ladi!")
        return
    _last[uid] = now_t
    persona = persona_for(st["genres"])
    caption = _caption(year, st, persona)
    kb = _kb(ctx.app, st, uid)
    data = sharecard.render_wrapped(ctx.user.get("first_name") or "", year, st["watched"], st.get("hours") or 0,
                                    st.get("likes") or 0, [genres.name(k) for k in st["genres"]], persona,
                                    _posters(ctx.app, st["top"]), ctx.app.brand, ctx.app.bot_username)
    if data is None:                                        # Pillow yo'q — oddiy matn
        ctx.send(caption, kb)
        return
    params = {"chat_id": ctx.chat_id, "caption": ctx.tr(caption)}
    params.update(ctx.bot._common(ctx.tr_kb(kb)))
    try:
        ctx.bot.call("sendPhoto", params, files={"photo": InputFile("kino-yilingiz.jpg", data, "image/jpeg")})
    except TelegramError as exc:
        log.warning("Kartochka yuborilmadi (%s): %s", uid, exc)
        ctx.send(caption, kb)
