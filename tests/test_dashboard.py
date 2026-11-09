from datetime import date
from pathlib import Path
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"


class DashboardTests(unittest.TestCase):
    def setUp(self):
        records = []
        for day, change in (("2026-01-02", None), ("2026-01-05", -12.0)):
            record = {"date": day, "previous_date": "2026-01-02" if change is not None else None,
                      "10Y_2Y_spread_bp": 20.0}
            for maturity in ("2Y", "5Y", "10Y", "30Y"):
                record[maturity] = 4.0
                record[f"{maturity}_change_bp"] = change
            records.append(record)
        patcher = patch("analytics.get_yield_history", return_value=records)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_data_and_filters(self):
        app = AppTest.from_file(str(APP)).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 5)
        self.assertGreater(len(app.dataframe[0].value), 0)
        app.sidebar.multiselect[0].set_value([]).run()
        self.assertFalse(app.exception)
        self.assertIn("Select at least one maturity", app.info[0].value)
        app.sidebar.date_input[0].set_value((date(2026, 1, 3), date(2026, 1, 4))).run()
        self.assertFalse(app.exception)
        self.assertIn("No observations", app.info[0].value)

    def test_alert_threshold_changes(self):
        app = AppTest.from_file(str(APP)).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.warning), 4)
        app.sidebar.number_input[0].set_value(13.0).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.warning), 0)
        self.assertIn("No available yield changes", app.success[0].value)

    def test_missing_database_message(self):
        import sqlite3
        with patch("analytics.get_yield_history", side_effect=sqlite3.OperationalError("missing")):
            app = AppTest.from_file(str(APP)).run()
        self.assertFalse(app.exception)
        self.assertIn("No readable yield database", app.info[0].value)
