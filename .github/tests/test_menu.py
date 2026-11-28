"""📱 Bot pastki menyusi: yangi tugmalar (Seriallar, Davom etish, Saqlanganlar, Siz uchun) va ularning ishlashi."""
import unittest

from tests.harness import add_movie, cleanup, make_app, message
from app.core import process_update


class MenuCase(unittest.TestCase):
    def setUp(self):
        self.app = make_app()
        self.db = self.app.db

    def tearDown(self):
        cleanup(self.app)

    def say(self, uid, text):
        self.app.bot.sent.clear()
        process_update(self.app, message(uid, text))
        return "\n".join(self.app.bot.texts(uid)) + "\n" + str(self.app.bot.sent)

    def test_menu_has_new_buttons(self):
        from app.keyboards import user_menu
        flat = [b["text"] for row in user_menu(False, True)["keyboard"] for b in row]
        for label in ("📺 Seriallar", "▶️ Davom etish", "🔖 Saqlanganlar", "🎯 Siz uchun", "🎲 Tasodifiy kino"):
            self.assertIn(label, flat)
        self.assertTrue(all(len(row) <= 3 for row in user_menu(True, True)["keyboard"]))      # telefonda qator 3 tadan oshmasin

    def test_saved_button_works_and_is_empty_safe(self):
        self.assertIn("Hali hech narsa saqlanmagan", self.say(5, "🔖 Saqlanganlar"))
        mid = add_movie(self.app, 31, "Saqlangan kino")
        self.db.add_saved_many(5, [mid])
        self.assertIn("Saqlangan kino", self.say(5, "🔖 Saqlanganlar"))

    def test_foryou_falls_back_to_popular_then_personal(self):
        add_movie(self.app, 41, "Ommabop kino")
        self.assertIn("Hozir ommabop", self.say(6, "🎯 Siz uchun"))
        a = add_movie(self.app, 42, "Komediya bir")
        b = add_movie(self.app, 43, "Komediya ikki")
        for m in (a, b):
            self.db.x("UPDATE movies SET genres=',comedy,' WHERE id=?", (m,))
        self.db.touch_history(6, a, 0)
        out = self.say(6, "/sizuchun")
        self.assertIn("Siz uchun", out)
        self.assertIn("Komediya ikki", out)
        self.assertNotIn("Komediya bir", out.split("Siz uchun", 1)[1].split("Tanlang")[0])      # ko'rgani qaytarilmaydi

    def test_continue_lists_series_with_last_part(self):
        self.assertIn("Hali serial ko'rmagansiz", self.say(7, "▶️ Davom etish"))
        mid = add_movie(self.app, 51, "Telenovela X", cat="serial")
        self.db.add_part(mid, "F2", "video")
        self.db.add_part(mid, "F3", "video")
        p2 = self.db.get_part_by_no(mid, 2)
        self.db.touch_history(7, mid, p2["id"])
        out = self.say(7, "/davom")
        self.assertIn("Telenovela X", out)
        self.assertIn("2-qism", out)

    def test_russian_and_english_menu_buttons_route_to_same_handlers(self):
        self.assertIn("Hali serial ko'rmagansiz", self.say(8, "▶️ Продолжить"))
        self.assertIn("Hali hech narsa saqlanmagan", self.say(8, "🔖 Saved"))
        self.assertTrue(self.say(8, "🎯 Для вас").strip())


if __name__ == "__main__":
    unittest.main()
