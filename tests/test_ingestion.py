from datetime import date
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import Mock, patch
import xml.etree.ElementTree as ET

import requests

from data_loader import NS, TreasuryDataError, get_treasury_data, parse_treasury_data
from database import import_treasury_data


def entry(value="4.25", day="2026-01-02"):
    return ET.fromstring(f'''<entry xmlns="{NS['atom']}" xmlns:m="{NS['m']}" xmlns:d="{NS['d']}">
    <content><m:properties><d:NEW_DATE>{day}T00:00:00</d:NEW_DATE>
    <d:BC_2YEAR>{value}</d:BC_2YEAR><d:BC_5YEAR>4.3</d:BC_5YEAR>
    <d:BC_10YEAR>4.4</d:BC_10YEAR><d:BC_30YEAR>4.5</d:BC_30YEAR>
    </m:properties></content></entry>''')


class IngestionTests(unittest.TestCase):
    def test_valid_record(self):
        record = parse_treasury_data([entry()])[0]
        self.assertEqual(record["date"], date(2026, 1, 2))
        self.assertEqual(record["2Y"], 4.25)

    def test_invalid_yields_and_dates(self):
        for value in ("", "NaN", "inf", "unknown"):
            with self.subTest(value=value), self.assertRaises(TreasuryDataError):
                parse_treasury_data([entry(value)])
        with self.assertRaises(TreasuryDataError):
            parse_treasury_data([entry(day="invalid")])
        missing = entry()
        properties = missing.find("atom:content/m:properties", NS)
        properties.remove(properties.find("d:BC_2YEAR", NS))
        with self.assertRaises(TreasuryDataError):
            parse_treasury_data([missing])

    def test_empty_and_duplicate_data(self):
        for entries in ([], [entry(), entry()]):
            with self.assertRaises(TreasuryDataError):
                parse_treasury_data(entries)

    @patch("data_loader.requests.get")
    def test_http_error(self, get):
        get.return_value.raise_for_status.side_effect = requests.HTTPError("503")
        with self.assertRaises(requests.HTTPError):
            get_treasury_data(2026)
        self.assertEqual(get.call_args.kwargs["timeout"], 30)

    @patch("data_loader.requests.get")
    def test_malformed_or_unexpected_feed(self, get):
        for body in (b"<broken", b"<html/>", f'<feed xmlns="{NS["atom"]}"/>'.encode()):
            get.return_value = Mock(content=body)
            with self.assertRaises(TreasuryDataError):
                get_treasury_data(2026)

    @patch("database.get_treasury_data")
    def test_repeat_import_corrections_and_failed_import(self, get):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "market.db"
            get.return_value = [entry()]
            self.assertEqual(import_treasury_data(path, 2026), (1, 1))
            self.assertEqual(import_treasury_data(path, 2026), (1, 1))
            get.return_value = [entry("4.5")]
            self.assertEqual(import_treasury_data(path, 2026), (1, 1))
            get.return_value = [entry("5"), entry("bad", "2026-01-03")]
            with self.assertRaises(TreasuryDataError):
                import_treasury_data(path, 2026)
            with sqlite3.connect(path) as connection:
                self.assertEqual(connection.execute("SELECT yield_2y FROM treasury_yields").fetchall(), [(4.5,)])


if __name__ == "__main__":
    unittest.main()
