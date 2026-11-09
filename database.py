"""Import Treasury yields into SQLite without duplicate dates."""

import argparse
from contextlib import closing
import sqlite3
import sys

import requests

from data_loader import TreasuryDataError, get_treasury_data, parse_treasury_data


def import_treasury_data(database_path="market_data.db", year=None):
    # Fetch and validate the entire response before opening or changing the database.
    records = parse_treasury_data(get_treasury_data(year))
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS treasury_yields (
                    date TEXT PRIMARY KEY,
                    yield_2y REAL,
                    yield_5y REAL,
                    yield_10y REAL,
                    yield_30y REAL
                )
            """)
            connection.executemany("""
                INSERT INTO treasury_yields VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(date) DO UPDATE SET
                    yield_2y = excluded.yield_2y,
                    yield_5y = excluded.yield_5y,
                    yield_10y = excluded.yield_10y,
                    yield_30y = excluded.yield_30y
            """, [(r["date"].isoformat(), r["2Y"], r["5Y"], r["10Y"], r["30Y"])
                  for r in records])
        total = connection.execute("SELECT COUNT(*) FROM treasury_yields").fetchone()[0]
    return len(records), total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, help="Treasury year (default: current year)")
    parser.add_argument("--database", default="market_data.db")
    args = parser.parse_args()
    try:
        imported, total = import_treasury_data(args.database, args.year)
    except (requests.RequestException, TreasuryDataError, sqlite3.Error) as exc:
        print(f"Import failed: {exc}", file=sys.stderr)
        return 1
    print(f"Imported/updated {imported} observations. Rows in database: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
