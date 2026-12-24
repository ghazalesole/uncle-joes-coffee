import sqlite3
import unittest

from run import audit, load


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        load(self.db)

    def failures(self):
        return [(r["day"], r["store"], r["status"]) for r in audit(self.db)
                if r["status"] != "PASS"]

    def test_two_days_and_three_stores(self):
        rows = audit(self.db)
        self.assertEqual(len(rows), 6)
        self.assertEqual(self.failures(), [])
        self.assertEqual(sum(row["actual_orders"] for row in rows), 9)
        self.assertEqual(sum(row["actual_cents"] for row in rows), 5160)

    def test_missing_ticket(self):
        self.db.execute("DELETE FROM orders WHERE store='Harbor' AND order_id='02'")
        self.assertEqual(self.failures(), [("2025-01-15", "Harbor", "MISMATCH")])

    def test_offsetting_errors_are_visible_despite_correct_chain_total(self):
        self.db.execute("UPDATE orders SET sales_cents = sales_cents + 1 WHERE order_id='A1'")
        self.db.execute("UPDATE orders SET sales_cents = sales_cents - 1 "
                        "WHERE store='Harbor' AND order_id='02'")
        self.assertEqual(self.failures(), [("2025-01-15", "Harbor", "MISMATCH"),
                                           ("2025-01-15", "Mill", "MISMATCH")])

    def test_count_only_mismatch(self):
        self.db.execute("UPDATE closing_report SET order_count=2 WHERE store='Grove' "
                        "AND day='2025-01-15'")
        self.assertEqual(self.failures(), [("2025-01-15", "Grove", "MISMATCH")])

    def test_missing_groups_on_either_side(self):
        self.db.execute("DELETE FROM orders WHERE day='2025-01-15' AND store='Grove'")
        self.db.execute("DELETE FROM closing_report WHERE day='2025-01-16' AND store='Mill'")
        self.assertEqual(self.failures(), [("2025-01-15", "Grove", "NO ORDERS"),
                                           ("2025-01-16", "Mill", "NO CLOSING REPORT")])

    def test_duplicate_order_key_is_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO orders SELECT * FROM orders LIMIT 1")


if __name__ == "__main__":
    unittest.main()
