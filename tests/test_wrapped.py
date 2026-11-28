"""🎞 «Kino yilingiz»: bazadagi hisob, rasm kartochka va /yil buyrug'i."""
import io
import unittest

from app import sharecard
from app.core import process_update
from app.handlers import wrapped
from tests.harness import add_movie, cleanup, make_app, message


def _jpeg(color):
    from PIL import Image
    b = io.BytesIO()
    Image.new("RGB", (400, 600), color).save(b, "JPEG")
    return b.getvalue()


class WrappedCase(unittest.TestCase):
    def setUp(self):
        self.app = make_app()
        wrapped._last.clear()
        self.db = self.app.db

    def tearDown(self):
        cleanup(self.app)

    def movie(self, code, title, genres="", cat="movie", dur=0):
        mid = add_movie(self.app, code, title, cat=cat)
        self.db.x("UPDATE movies SET genres=?, duration=? WHERE id=?", (genres, dur * 60, mid))
        return mid

    def test_top_prefers_likes_skips_dislikes_and_music(self):
        a = self.movie(701, "Oddiy", ",comedy,", dur=90)
        b = self.movie(702, "Yoqqan", ",comedy,", dur=100)
        c = self.movie(703, "Yoqmagan", ",drama,", dur=80)
        m = self.movie(704, "Qo'shiq", cat="music")
        for mid in (a, b, c, m):
            self.db.touch_history(9, mid)
        self.db.x("INSERT INTO ratings(user_id, movie_id, value, at) VALUES (9,?,1,1)", (b,))
        self.db.x("INSERT INTO ratings(user_id, movie_id, value, at) VALUES (9,?,-1,1)", (c,))
        st = self.db.wrapped(9, 0)
        ids = [t["id"] for t in st["top"]]
        self.assertEqual(ids[0], b)                       # 👍 berilgani birinchi
        self.assertNotIn(c, ids)                          # 👎 berilgani kartochkaga chiqmaydi
        self.assertNotIn(m, ids)                          # musiqa ham
        self.assertEqual(st["watched"], 4)
        self.assertEqual(st["genres"][0], "comedy")

    def test_stats_ignore_other_users_and_old_years(self):
        a = self.movie(711, "Biri")
        self.db.touch_history(1, a)
        self.assertEqual(self.db.wrapped(2, 0)["watched"], 0)
        self.assertEqual(self.db.wrapped(1, 2**40)["watched"], 0)      # kelajak sanasidan keyin — hech narsa yo'q

    def test_persona(self):
        self.assertEqual(wrapped.persona_for(["comedy", "drama"]), "Kulgu ixlosmandi")
        self.assertEqual(wrapped.persona_for([]), "Kino ishqibozi")
        self.assertEqual(wrapped.persona_for(["nomalum"]), "Kino ishqibozi")

    @unittest.skipUnless(sharecard.available(), "Pillow kerak")
    def test_card_is_story_sized_jpeg(self):
        from PIL import Image
        data = sharecard.render_wrapped("Ali 🎬", 2026, 47, 63.5, 12, ["Komediya", "Drama"], "Kulgu ixlosmandi",
                                        [_jpeg((180, 40, 40)), b"buzuq-rasm"], "Marvarid Media", "bot")
        im = Image.open(io.BytesIO(data))
        self.assertEqual(im.size, (1080, 1920))
        self.assertEqual(im.format, "JPEG")
        # posterlarsiz, bo'sh janrlar bilan ham yiqilmaydi
        self.assertTrue(sharecard.render_wrapped("", 2026, 1, 0, 0, [], "", [], "M", ""))

    def test_command_without_history_gives_friendly_text(self):
        process_update(self.app, message(5, "/yil"))
        self.assertIn("hali kino ko'rmagansiz", self.app.bot.texts(5)[-1])
        self.assertFalse([n for n, a, k in self.app.bot.sent if n == "sendPhoto"])

    @unittest.skipUnless(sharecard.available(), "Pillow kerak")
    def test_command_sends_photo_card_and_respects_cooldown(self):
        for i in range(3):
            self.db.touch_history(5, self.movie(721 + i, f"Kino {i}", ",action,"))
        process_update(self.app, message(5, "/yil"))
        photos = [a[0] for n, a, k in self.app.bot.sent if n == "sendPhoto"]
        self.assertEqual(len(photos), 1)
        self.assertEqual(photos[0]["chat_id"], 5)
        self.assertIn("<b>3</b>", photos[0]["caption"])
        self.assertIn("Adrenalin ovchisi", photos[0]["caption"])
        process_update(self.app, message(5, "/yil"))                    # darrov qayta — rasm emas, kutish xabari
        self.assertEqual(len([1 for n, a, k in self.app.bot.sent if n == "sendPhoto"]), 1)
        self.assertIn("hozirgina", self.app.bot.texts(5)[-1])


if __name__ == "__main__":
    unittest.main()
