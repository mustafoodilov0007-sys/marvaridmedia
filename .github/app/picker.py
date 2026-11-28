"""🎯 «Nima ko'raman?»: kim bilan, qanday kayfiyatda va qancha vaqt bor — shunga qarab kino tanlash (yozmasdan topish).

Toza hisob-kitob (bazaga tegmaydi): katalog qatorlari ro'yxati keladi, mos kelganlari ball bo'yicha saralanib qaytadi.
Mos kino kam chiqsa, shartlar bosqichma-bosqich yumshatiladi — natija hech qachon bo'sh qolmasin
(faqat «oila bilan» uchun xavfsizlik cheklovi hech qachon yumshatilmaydi).
"""

from __future__ import annotations

import random
from typing import Dict, List, Sequence, Tuple

from . import genres

WHO = ("alone", "couple", "family", "friends")
MOOD = ("laugh", "thrill", "cry", "inspire", "scary", "action", "relax")
TIME = ("short", "night", "binge")

# kayfiyat → mos janrlar
MOOD_GENRES: Dict[str, Tuple[str, ...]] = {
    "laugh":   ("comedy", "family", "musical", "animation"),
    "thrill":  ("thriller", "crime", "criminal", "mafia"),
    "cry":     ("drama", "romance", "biography", "war"),
    "inspire": ("biography", "sport", "history", "docu", "adventure"),
    "scary":   ("horror", "ghost", "vampire", "zombie"),
    "action":  ("action", "superhero", "marvel", "dc", "war", "adventure"),
    "relax":   ("comedy", "romantic", "family", "animation", "musical"),
}
# kim bilan → yoqadigan janrlar
WHO_GENRES: Dict[str, Tuple[str, ...]] = {
    "alone":   (),
    "couple":  ("romantic", "romance", "comedy", "drama"),
    "family":  ("family", "animation", "adventure", "comedy", "musical"),
    "friends": ("comedy", "action", "adventure", "superhero", "horror", "thriller"),
}
# oila bilan ko'rishga mos kelmaydigan janrlar (hech qachon yumshatilmaydi)
FAMILY_BAD = frozenset({"horror", "thriller", "criminal", "mafia", "zombie", "vampire", "ghost", "war", "crime"})

SHORT_MAX = 80 * 60        # «qisqa» — ~1 soat atrofida (soniyada)
NIGHT_MIN, NIGHT_MAX = 70 * 60, 200 * 60


def _gs(r) -> set:
    return set(genres.parse(r["genres"]))


def _is_binge(r) -> bool:
    return r["category"] == "serial" or (r["parts"] or 0) >= 4


def _time_ok(r, time: str) -> bool:
    if not time:
        return True
    if time == "binge":
        return _is_binge(r)
    if _is_binge(r):
        return False
    d = r["duration"] or 0
    if time == "short":
        return d == 0 or d <= SHORT_MAX
    return d == 0 or NIGHT_MIN <= d <= NIGHT_MAX          # night


def _safe(r, who: str) -> bool:
    if who != "family":
        return True
    age = r["age"] or 0
    return not (_gs(r) & FAMILY_BAD) and age < 16


def _score(r, rank: int, total: int, who: str, mood: str, time: str, seen: bool) -> Tuple[float, List[str]]:
    gs = _gs(r)
    mood_hit = [g for g in MOOD_GENRES.get(mood, ()) if g in gs]
    who_hit = [g for g in WHO_GENRES.get(who, ()) if g in gs]
    sc = 3.0 * len(mood_hit) + 1.5 * len(who_hit)
    sc += 2.0 * (1 - rank / max(total, 1))                          # ommabopligi (qator tartibi bo'yicha)
    sc += min(2.0, (r["likes"] or 0) * 0.25) - min(2.0, (r["dislikes"] or 0) * 0.5)
    try:
        sc += float(r["imdb"] or 0) / 5.0                           # IMDb 8.0 → +1.6
    except (TypeError, ValueError):
        pass
    if time == "short" and 0 < (r["duration"] or 0) <= SHORT_MAX:
        sc += 1.0
    if seen:
        sc -= 3.0                                                   # ko'rgan bo'lsa — pastga tushadi (lekin chiqib ketmaydi)
    return sc, (mood_hit or who_hit)


def pick(rows: Sequence, who: str = "", mood: str = "", time: str = "", seen: frozenset = frozenset(),
         seed: int = 0, limit: int = 18) -> Tuple[List[Tuple[object, str]], int]:
    """→ ([(qator, «nega mos» izohi), …], yumshatish bosqichi: 0 — hammasi mos, 1+ — shartlar yumshatildi)."""
    who = who if who in WHO else ""
    mood = mood if mood in MOOD else ""
    time = time if time in TIME else ""
    total = len(rows)
    safe = [(i, r) for i, r in enumerate(rows) if _safe(r, who)]

    def stage(use_time: bool, use_who: bool, use_mood: bool):
        out = []
        for i, r in safe:
            if use_time and not _time_ok(r, time):
                continue
            if use_mood and mood and not (_gs(r) & set(MOOD_GENRES[mood])):
                continue
            sc, hit = _score(r, i, total, who if use_who else "", mood if use_mood else "", time if use_time else "", r["id"] in seen)
            out.append((sc, r, hit))
        return out

    plan = ((True, True, True), (False, True, True), (False, False, True), (False, False, False))
    rng = random.Random(seed)
    ranked, used, lvl = [], set(), 0
    for n, (t, w, m) in enumerate(plan):
        found = sorted((x for x in stage(t, w, m) if x[1]["id"] not in used),
                       key=lambda x: -(x[0] + rng.random() * 1.5))       # seed o'zgarsa — tartib biroz o'zgaradi
        for x in found:                                                  # qat'iy mosi birinchi, yetmasa yumshoqrog'i qo'shiladi
            used.add(x[1]["id"])
            ranked.append(x)
        if len(ranked) < 6:
            lvl = min(n + 1, len(plan) - 1)
        if len(ranked) >= limit:
            break
    ranked = ranked[:limit]
    res = []
    for _, r, hit in ranked:
        names = [genres.name(g) for g in hit[:2]]
        d = r["duration"] or 0
        mins = f"{round(d / 60)} daq" if d >= 60 and not _is_binge(r) else ""
        if _is_binge(r) and (r["parts"] or 0):
            mins = f"{r['parts']} qism"
        res.append((r, " · ".join(x for x in [", ".join(names), mins] if x)))
    return res, lvl
