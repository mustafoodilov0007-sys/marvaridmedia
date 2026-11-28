"""To'lovlar: Click/Payme (Telegram Payments), Stars, chek — summa tekshiruvi, takroriy to'lovdan himoya, daromad hisobi."""

import os
import time
import unittest

from tests.harness import cleanup, make_app, message, press


class Pay(unittest.TestCase):
    def setUp(self):
        os.environ["PROVIDER_TOKEN"] = "398062629:TEST:999999999_F91D8F69C042267444B74CC0B3C747757EB0E065"
        self.app = make_app()
        from app.core import process_update
        self.run = process_update
        db = self.app.db
        for pl in db.list_plans():
            db.deactivate_plan(pl["id"])
        self.plan = db.add_plan(30, 10000, 50)

    def tearDown(self):
        os.environ.pop("PROVIDER_TOKEN", None)
        cleanup(self.app)

    def invoices(self):
        return [(a, k) for n, a, k in self.app.bot.sent if n == "send_invoice"]

    def pre_checkout(self, uid, payload, amount, currency="UZS"):
        self.app.bot.sent.clear()
        self.run(self.app, {"update_id": 1, "pre_checkout_query": {"id": "pq", "from": {"id": uid, "first_name": "A"},
                                                                    "currency": currency, "total_amount": amount, "invoice_payload": payload}})
        return [a for n, a, k in self.app.bot.sent if n == "answer_pre_checkout_query"][-1]

    def paid(self, uid, payload, amount, charge="CH1"):
        self.run(self.app, {"update_id": 1, "message": {"message_id": 1, "date": 0, "from": {"id": uid, "first_name": "A"},
                                                         "chat": {"id": uid, "type": "private"},
                                                         "successful_payment": {"currency": "UZS", "total_amount": amount, "invoice_payload": payload,
                                                                                "telegram_payment_charge_id": charge, "provider_payment_charge_id": "PR1"}}})

    def test_invoice_has_provider_token_and_tiyin(self):
        self.run(self.app, message(5, "/start"))
        self.run(self.app, press(5, f"pr:inv:{self.plan}"))
        self.run(self.app, press(5, f"pr:inv:{self.plan}"))      # (eski ko'rinish: kalitsiz) — birinchi token ishlatiladi
        (a, k), = self.invoices()[-1:]
        self.assertEqual(k["currency"], "UZS")
        self.assertEqual(k["provider_token"], self.app.config.provider_token)
        self.assertEqual(a[4], [{"label": "Premium 1 oy", "amount": 1000000}])    # 10 000 so'm = 1 000 000 tiyin

    def test_full_payment_flow_and_idempotency(self):
        self.run(self.app, message(5, "/start"))
        payload = f"premp:{self.plan}:5"
        self.assertEqual(self.pre_checkout(5, payload, 1000000)[1], True)
        self.paid(5, payload, 1000000)
        self.assertGreater(self.app.db.premium_until(5), time.time() + 29 * 86400)
        p = self.app.db.q1("SELECT * FROM payments WHERE user_id=5")
        self.assertEqual((p["method"], p["amount"], p["currency"], p["status"]), ("provider", 10000, "UZS", "approved"))
        until = self.app.db.premium_until(5)
        self.paid(5, payload, 1000000)                          # Telegram qayta yuborsa — ikkinchi marta berilmaydi
        self.assertEqual(self.app.db.premium_until(5), until)
        self.assertEqual(self.app.db.val("SELECT COUNT(*) FROM payments WHERE user_id=5"), 1)
        from app import analytics
        self.assertEqual(analytics.build(self.app.db)["revenue"][-1]["premium_uzs"], 10000)

    def test_pre_checkout_rejects_bad_requests(self):
        ok = f"premp:{self.plan}:5"
        self.assertFalse(self.pre_checkout(5, ok, 999999)[1])             # summa mos emas
        self.assertFalse(self.pre_checkout(6, ok, 1000000)[1])            # boshqa odamning to'lovi
        self.assertFalse(self.pre_checkout(5, ok, 1000000, "USD")[1])     # noto'g'ri valyuta
        self.assertFalse(self.pre_checkout(5, "premp:9999:5", 1000000)[1])  # tarif yo'q
        self.app.db.deactivate_plan(self.plan)
        self.assertFalse(self.pre_checkout(5, ok, 1000000)[1])            # tarif o'chirilgan

    def test_disabled_without_token_or_when_toggled_off(self):
        self.app.set_setting("premium_provider", "")
        self.run(self.app, message(5, "/start"))
        self.run(self.app, press(5, f"pr:inv:{self.plan}"))
        self.assertEqual(self.invoices(), [])
        self.assertFalse(self.pre_checkout(5, f"premp:{self.plan}:5", 1000000)[1])
        self.app.set_setting("premium_provider", "1")
        self.app.config.provider_token, self.app.config.provider_tokens = "", {}
        self.assertFalse(self.pre_checkout(5, f"premp:{self.plan}:5", 1000000)[1])

    def test_click_and_payme_buttons_use_their_own_tokens(self):
        self.app.config.provider_tokens = {"click": "TOK_CLICK", "payme": "TOK_PAYME"}
        self.app.config.provider_token = "TOK_CLICK"
        self.run(self.app, message(5, "/start"))
        self.run(self.app, press(5, f"pr:plan:{self.plan}"))
        labels = [b["text"] for n, a, k in self.app.bot.sent if n == "edit_message_text"
                  for x in list(a) + list(k.values()) if isinstance(x, dict) and "inline_keyboard" in x for row in x["inline_keyboard"] for b in row]
        self.assertTrue(any("Click" in t for t in labels) and any("Payme" in t for t in labels), labels)
        self.run(self.app, press(5, f"pr:inv:{self.plan}:payme"))
        self.run(self.app, press(5, f"pr:inv:{self.plan}:click"))
        self.assertEqual([k["provider_token"] for a, k in self.invoices()], ["TOK_PAYME", "TOK_CLICK"])
        self.assertTrue(self.pre_checkout(5, f"premp:{self.plan}:5", 1000000)[1])      # ikkalasidan keladigan to'lov qabul qilinadi

    def test_plan_menu_offers_provider_first(self):
        self.run(self.app, message(5, "/start"))
        self.run(self.app, press(5, f"pr:plan:{self.plan}"))
        data = [b.get("callback_data") for n, a, k in self.app.bot.sent if n == "edit_message_text"
                for x in list(a) + list(k.values()) if isinstance(x, dict) and "inline_keyboard" in x for row in x["inline_keyboard"] for b in row]
        self.assertTrue(data[0].startswith(f"pr:inv:{self.plan}"))


if __name__ == "__main__":
    unittest.main()


class ChargeIdUnique(unittest.TestCase):
    """💳 charge_id takrorlanmaydi: ikkinchi yozuv rad etiladi, eski bazadagi takrorlar yo'qolmaydi."""

    def setUp(self):
        self.app = make_app()
        self.db = self.app.db

    def tearDown(self):
        cleanup(self.app)

    def test_duplicate_charge_is_rejected_but_empty_is_allowed(self):
        a = self.db.create_payment(7, "premium", "stars", "approved", days=30, amount=100, currency="XTR", charge_id="C1")
        self.assertGreater(a, 0)
        self.assertEqual(self.db.create_payment(7, "premium", "stars", "approved", days=30, amount=100, currency="XTR", charge_id="C1"), 0)
        self.assertGreater(self.db.create_payment(7, "premium", "card", "pending", amount=5), 0)        # chek orqali: charge_id yo'q
        self.assertGreater(self.db.create_payment(7, "premium", "card", "pending", amount=5, charge_id=""), 0)
        self.assertEqual(self.db.val("SELECT COUNT(*) FROM payments WHERE charge_id='C1'"), 1)

    def test_migration_keeps_old_duplicates(self):
        self.db.x("DROP INDEX ux_payments_charge")
        for _ in range(3):
            self.db.x("INSERT INTO payments(user_id, kind, method, status, charge_id, created_at) VALUES (7,'premium','stars','approved','DUP',1)")
        self.db._migrate()                                                                              # takrorlar belgilanadi, index yaratiladi
        rows = [r[0] for r in self.db.q("SELECT charge_id FROM payments ORDER BY id")]
        self.assertEqual(rows[0], "DUP")
        self.assertTrue(all(r.startswith("DUP#dup") for r in rows[1:]))
        self.assertEqual(len(rows), 3)

    def test_redelivered_payment_grants_premium_once(self):
        from tests.harness import message
        from app.core import process_update
        upd = {"update_id": 1, "message": {"message_id": 1, "date": 0, "from": {"id": 9, "first_name": "A"},
               "chat": {"id": 9, "type": "private"},
               "successful_payment": {"currency": "XTR", "total_amount": 50, "invoice_payload": "prem:0",
                                      "telegram_payment_charge_id": "SAME", "provider_payment_charge_id": ""}}}
        process_update(self.app, message(9, "/start"))
        process_update(self.app, upd)
        until1 = self.db.get_user(9)["premium_until"]
        process_update(self.app, upd)
        self.assertEqual(self.db.get_user(9)["premium_until"], until1)
        self.assertEqual(self.db.val("SELECT COUNT(*) FROM payments WHERE charge_id='SAME'"), 1)
