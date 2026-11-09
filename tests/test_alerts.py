import unittest

from alerts import get_movement_alerts


class AlertTests(unittest.TestCase):
    def test_boundary_both_directions_and_below_threshold(self):
        record = {"date": "2026-11-05", "previous_date": "2026-11-04",
                  "2Y_change_bp": -12, "5Y_change_bp": 10,
                  "10Y_change_bp": 9.99, "30Y_change_bp": None}
        alerts = get_movement_alerts(record, 10)
        self.assertEqual([(a["maturity"], a["direction"]) for a in alerts],
                         [("2Y", "fell"), ("5Y", "rose")])
        self.assertEqual(alerts[0]["previous_date"], "2026-11-04")
        self.assertEqual(get_movement_alerts(record, 13), [])

    def test_missing_and_nonfinite_comparisons(self):
        self.assertEqual(get_movement_alerts({"date": "2026-01-02"}), [])
        self.assertEqual(get_movement_alerts({"2Y_change_bp": float("nan")}), [])

    def test_invalid_threshold(self):
        for threshold in (0, -1, float("inf"), float("nan")):
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                get_movement_alerts({}, threshold)
