from pathlib import Path
import sqlite3
import tempfile
import unittest

from analytics import get_yield_history


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "market.db"
        with sqlite3.connect(self.path) as connection:
            connection.execute("CREATE TABLE treasury_yields (date TEXT PRIMARY KEY, yield_2y REAL, yield_5y REAL, yield_10y REAL, yield_30y REAL)")
            connection.executemany("INSERT INTO treasury_yields VALUES (?, ?, ?, ?, ?)", [
                ("2026-01-05", 4.10, 4.2, 4.0, 4.5),
                ("2026-01-02", 4.00, 4.3, 4.2, 4.5),
            ])

    def test_chronology_changes_and_inversion(self):
        first, latest = get_yield_history(self.path)
        self.assertEqual(first["date"], "2026-01-02")
        self.assertIsNone(first["2Y_change_bp"])
        self.assertEqual(latest["previous_date"], "2026-01-02")
        self.assertEqual(latest["2Y_change_bp"], 10)
        self.assertEqual(latest["10Y_change_bp"], -20)
        self.assertEqual(latest["30Y_change_bp"], 0)
        self.assertEqual(latest["10Y_2Y_spread_bp"], -10)

    def test_filter_keeps_preceding_observation(self):
        records = get_yield_history(self.path, "2026-01-05", "2026-01-05")
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["2Y_change_bp"], 10)
        self.assertEqual(get_yield_history(self.path, "2027-01-01"), [])

    def test_invalid_bounds(self):
        for start, end in [("bad", None), ("2026-02-01", "2026-01-01")]:
            with self.assertRaises(ValueError):
                get_yield_history(self.path, start, end)

    def test_missing_database_is_not_created(self):
        missing = self.path.parent / "missing.db"
        with self.assertRaises(sqlite3.OperationalError):
            get_yield_history(missing)
        self.assertFalse(missing.exists())

    def test_empty_database(self):
        with sqlite3.connect(self.path) as connection:
            connection.execute("DELETE FROM treasury_yields")
        self.assertEqual(get_yield_history(self.path), [])
