import unittest

from alert import REVIEWS, THIRD_REVIEW, incident_log, replay


class AlertTests(unittest.TestCase):
    def test_duplicate_does_not_trigger_before_second_review_arrives(self):
        rows = list(replay())
        self.assertIn(("08:30", "Pier", 1, "CLEAR"), rows)
        self.assertIn(("08:45", "Pier", 2, "ALERT"), rows)

    def test_exact_hour_counts_until_next_check(self):
        rows = list(replay())
        self.assertIn(("09:00", "Pier", 2, "ALERT"), rows)
        self.assertIn(("09:15", "Pier", 1, "CLEAR"), rows)

    def test_other_store_and_higher_ratings_do_not_trigger(self):
        park = [(n, status) for _, store, n, status in replay() if store == "Park"]
        self.assertEqual(park, [(1, "CLEAR")] * 3 + [(0, "CLEAR")])

    def test_repeated_positive_checks_open_one_incident(self):
        pier = [(row.event, row.incident_no) for row in incident_log() if row.store == "Pier"]
        self.assertEqual(pier, [
            ("IDLE", None), ("OPENED", 1), ("ACTIVE", 1), ("CLEARED", 1)
        ])

    def test_new_alert_after_clear_gets_its_own_number(self):
        rows = incident_log(REVIEWS + [THIRD_REVIEW], periods=8)
        pier = [(r.event, r.incident_no) for r in rows if r.store == "Pier"]
        self.assertEqual(pier[3:], [
            ("CLEARED", 1), ("OPENED", 2), ("ACTIVE", 2), ("CLEARED", 2), ("IDLE", None)
        ])

    def test_only_reviews_at_or_inside_both_endpoints_count(self):
        events = [
            ("Shop", "a", 1, "2025-06-04 07:29:59"),
            ("Shop", "b", 1, "2025-06-04 07:30:00"),
            ("Shop", "c", 1, "2025-06-04 08:30:00"),
            ("Shop", "d", 1, "2025-06-04 08:30:01"),
        ]
        first, second = incident_log(events, periods=2)
        self.assertEqual((first.one_stars, first.event), (2, "OPENED"))
        self.assertEqual((second.one_stars, second.event), (2, "ACTIVE"))

    def test_silent_window_closes_once(self):
        events = [("Shop", key, 1, "2025-06-04 07:30:00") for key in ("a", "b")]
        self.assertEqual([(r.one_stars, r.event) for r in incident_log(events)], [
            (2, "OPENED"), (0, "CLEARED"), (0, "IDLE"), (0, "IDLE")
        ])

    def test_simultaneous_incidents_with_overlapping_ids(self):
        events = REVIEWS + [
            ("Park", "P1", 1, "2025-06-04 08:29:00"),
            ("Park", "P1", 1, "2025-06-04 08:29:00"),
        ]
        openings = [(row.checked_at[11:16], row.store, row.incident_no, row.one_stars)
                    for row in incident_log(events) if row.event == "OPENED"]
        self.assertEqual(openings, [("08:30", "Park", 1, 2), ("08:45", "Pier", 1, 2)])

    def test_empty_feed_does_not_invent_stores(self):
        self.assertEqual(list(incident_log([])), [])


if __name__ == "__main__":
    unittest.main()
