"""🔐 Saytga Telegram orqali kirish: sayt bir martalik havola beradi, foydalanuvchi botda «Ha, men» ni bosadi."""

from __future__ import annotations

from ..core import Ctx, router
from ..keyboards import DANGER, SUCCESS, btn, ikb
from ..utils import esc, fmt_datetime


def device_label(ua: str) -> str:
    """User-Agent → qisqa o'qiladigan ko'rinish: «Chrome · Android». Noma'lum bo'lsa — «noma'lum qurilma»."""
    u = (ua or "").lower()
    if not u:
        return "noma'lum qurilma"
    browser = next((n for k, n in (("edg/", "Edge"), ("opr/", "Opera"), ("yabrowser", "Yandex"), ("samsungbrowser", "Samsung Internet"),
                                   ("firefox", "Firefox"), ("chrome", "Chrome"), ("safari", "Safari")) if k in u), "Brauzer")
    system = next((n for k, n in (("android", "Android"), ("iphone", "iPhone"), ("ipad", "iPad"), ("windows", "Windows"),
                                  ("mac os", "macOS"), ("linux", "Linux")) if k in u), "")
    return f"{browser} · {system}" if system else browser


def ask_confirm(ctx: Ctx, token: str) -> None:
    row = ctx.db.get_login_token(token) if token else None
    if not row or row["status"] != "pending":
        ctx.send("⏳ <b>Kirish havolasi eskirgan.</b>\n\nSaytga qaytib, «Telegram orqali kirish» tugmasini qaytadan bosing.")
        return
    ip = (row["ip"] if "ip" in row.keys() else "") or "—"
    ua = row["ua"] if "ua" in row.keys() else ""
    ctx.send("🔐 <b>Saytga kirish</b>\n\n"
             f"<b>{esc(ctx.app.brand)}</b> saytiga <b>{esc(ctx.user.get('first_name') or 'sizning')}</b> hisobingiz bilan kirilmoqda.\n\n"
             f"🌐 IP: <code>{esc(ip)}</code>\n"
             f"💻 Qurilma: {esc(device_label(ua))}\n"
             f"🕒 So'rov vaqti: {fmt_datetime(row['created_at'])}\n\n"
             "Bu siz bo'lsangiz — «✅ Ha, men» ni bosing.\n"
             "⚠️ Agar siz so'ramagan bo'lsangiz, <b>bosmang</b> — «❌ Yo'q» ni tanlang.",
             ikb([btn("✅ Ha, men", f"wl:ok:{token}", style=SUCCESS)], [btn("❌ Yo'q", f"wl:no:{token}", style=DANGER)]))


@router.callback("wl", gate=False)
def cb_weblogin(ctx: Ctx) -> None:
    parts = ctx.data.split(":", 2)
    if len(parts) < 3:
        return
    action, token = parts[1], parts[2]
    if action == "ok":
        if ctx.db.bind_login_token(token, ctx.user_id, ctx.user.get("first_name") or "Foydalanuvchi"):
            ctx.answer("✅ Tasdiqlandi")
            ctx.edit("✅ <b>Tasdiqlandi!</b>\n\nBrauzerga (saytga) qayting — kirish avtomatik bajariladi.")
        else:
            ctx.answer("⏳ Havola eskirgan. Saytda qaytadan urinib ko'ring.", alert=True)
    else:
        ctx.db.drop_login_token(token)
        ctx.answer("Bekor qilindi")
        ctx.edit("❌ Kirish bekor qilindi.")
