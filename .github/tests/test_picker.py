"""🎯 «Nima ko'raman?»: janr/vaqt/kim bilan qoidalari, oilaviy xavfsizlik, yumshatish va API."""
import unittest

from app import picker
from tests.harness import WebServer, add_movie, cleanup, make_app


class PickerCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = make_app()
        db = cls.app.db
        cls.ids = {}

        def mk(code, title, genres, cat="movie", dur=0, age=0, parts=0):
            mid = add_movie(cls.app, code, title, cat=cat)
            db.x("UPDATE movies SET genres=?, duration=?, age=? WHERE id=?", (genres, dur * 60, age, mid))
            cls.ids[title] = mid
        mk(901, "Kulgi", ",comedy,", dur=95)
        mk(902, "Qorqinch", ",horror,", dur=100, age=18)
        mk(903, "Oila multi", ",family,animation,", cat="cartoon", dur=85, age=6)
        mk(904, "Qisqa komediya", ",comedy,", dur=60)
        mk(905, "Triller serial", ",thriller,", cat="serial")
        mk(906, "Melodrama", ",romance,", dur=120)
        db.__dict__.pop("_memo", None)
        cls.web = WebServer(cls.app)

    @classmethod
    def tearDownClass(cls):
        cleanup(cls.app)

    def titles(self, **kw):
        res, lvl = picker.pick(self.app.db.pick_pool(), **kw)
        return [r["title"] for r, _ in res], lvl

    def test_mood_filters_by_genre(self):
        t, lvl = self.titles(mood="scary")
        self.assertEqual(t[0], "Qorqinch")

    def test_family_never_gets_scary_or_18plus(self):
        for mood in ("scary", "thrill", "laugh", ""):
            t, _ = self.titles(who="family", mood=mood)
            self.assertNotIn("Qorqinch", t)
            self.assertNotIn("Triller serial", t)

    def test_time_binge_is_serial_and_short_is_not(self):
        t, _ = self.titles(time="binge", mood="thrill")
        self.assertEqual(t[0], "Triller serial")
        t, _ = self.titles(time="short", mood="laugh")
        self.assertEqual(t[0], "Qisqa komediya")
        self.assertLess(t.index("Qisqa komediya"), t.index("Triller serial"))      # serial faqat to'ldirish uchun, oxirida

    def test_relaxes_instead_of_empty(self):
        t, lvl = self.titles(who="couple", mood="scary", time="binge")
        self.assertTrue(t)
        self.assertGreater(lvl, 0)

    def test_seed_changes_order_only_among_matches(self):
        a = self.titles(mood="laugh", seed=1)[0]
        b = self.titles(mood="laugh", seed=7)[0]
        self.assertEqual(set(a), set(b))

    def test_api_ok_and_ignores_garbage_params(self):
        st, d = self.web.json("/api/pick?who=family&mood=laugh&time=night&seed=5&page=0", uid=5)
        self.assertEqual(st, 200)
        self.assertTrue(d["ok"])
        self.assertTrue(all("why" in it for it in d["items"]))
        self.assertNotIn("Qorqinch", [it["title"] for it in d["items"]])
        st, d = self.web.json("/api/pick?who=<script>&mood=%00&time=x&seed=abc&page=-4", uid=5)
        self.assertEqual(st, 200)
        self.assertTrue(d["ok"])

    def test_strict_matches_come_first_and_relaxed_flag(self):
        t, lvl = self.titles(mood="scary")
        self.assertEqual(t[0], "Qorqinch")
        self.assertGreater(lvl, 0)                      # faqat 1 ta qo'rqinchli bor — qolganlari to'ldirildi


if __name__ == "__main__":
    unittest.main()
