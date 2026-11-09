"""Query Treasury history and measure changes between available observations."""

import argparse
from contextlib import closing
from datetime import date
from pathlib import Path
import sqlite3
import sys

MATURITIES = ("2Y", "5Y", "10Y", "30Y")


def get_yield_history(database_path="market_data.db", start_date=None, end_date=None):
    """Return chronological records; changes include the prior stored observation.

    Yields are percentages; changes and the 10Y–2Y spread are basis points.
    Date bounds are inclusive. A missing predecessor is represented by None.
    """
    for bound in (start_date, end_date):
        if bound is not None:
            date.fromisoformat(bound)
    if start_date and end_date and start_date > end_date:
        raise ValueError("Start date must be on or before end date.")
    uri = Path(database_path).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        rows = connection.execute("""
            SELECT date, yield_2y, yield_5y, yield_10y, yield_30y
            FROM treasury_yields ORDER BY date
        """).fetchall()
    history = []
    previous = None
    for row in rows:
        observation_date, *values = row
        record = {"date": observation_date,
                  "previous_date": previous[0] if previous else None}
        for index, maturity in enumerate(MATURITIES):
            value = values[index]
            prior_value = previous[index + 1] if previous else None
            record[maturity] = value
            record[f"{maturity}_change_bp"] = (
                round((value - prior_value) * 100, 6)
                if value is not None and prior_value is not None else None
            )
        record["10Y_2Y_spread_bp"] = (
            round((values[2] - values[0]) * 100, 6)
            if values[2] is not None and values[0] is not None else None
        )
        if (start_date is None or observation_date >= start_date) and (
            end_date is None or observation_date <= end_date
        ):
            history.append(record)
        previous = row
    return history


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", default="market_data.db")
    parser.add_argument("--start", help="Inclusive start date: YYYY-MM-DD")
    parser.add_argument("--end", help="Inclusive end date: YYYY-MM-DD")
    parser.add_argument("--limit", type=int, default=5, help="Latest observations to display")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    try:
        history = get_yield_history(args.database, args.start, args.end)
    except (sqlite3.Error, ValueError) as exc:
        print(f"Query failed: {exc}. Check the dates and run database.py first.", file=sys.stderr)
        return 1
    if not history:
        print("No observations found. Import data or adjust the date range.")
        return 0
    print("Yields: %. Changes: basis points versus previous stored observation.")
    print(f"{'Date':<12}" + "".join(f"{m:>9}{'Δ bp':>9}" for m in MATURITIES) + f"{'10Y–2Y bp':>13}")
    for record in history[-args.limit:]:
        def number(value):
            return "N/A" if value is None else f"{value:.2f}"
        print(f"{record['date']:<12}" + "".join(
            f"{number(record[m]):>9}{number(record[f'{m}_change_bp']):>9}" for m in MATURITIES
        ) + f"{number(record['10Y_2Y_spread_bp']):>13}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
