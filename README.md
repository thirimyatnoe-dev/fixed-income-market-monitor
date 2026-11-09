# Fixed-Income Market Monitor

A Python-based financial technology application for monitoring and analyzing fixed-income market data.

## Project Overview

The Fixed-Income Market Monitor is an educational financial technology project designed to demonstrate how market data can be collected, processed, stored, analyzed, and presented to a user.

## Version 1: Treasury yield monitor

- Retrieve fixed-income market data
- Clean and validate market data
- Store market data in a SQL database
- Retrieve and query stored data
- Calculate basic fixed-income metrics
- Analyze yield movements
- Visualize historical market data
- Provide basic market-movement alerts

V1 tracks US Treasury yields for 2-, 5-, 10-, and 30-year maturities.
Bond-price analysis is reserved for V2. Data updates require running the importer;
alerts appear on screen and do not send notifications.

## Technology

- Python
- pandas
- SQL
- SQLite
- Streamlit
- Git/GitHub

## Project Architecture

Market Data  
↓  
Python Data Ingestion  
↓  
Data Cleaning & Validation  
↓  
SQL Database  
↓  
Financial Analytics  
↓  
Streamlit Interface  
↓  
Market Monitor

## Future Expansion

The project may be expanded during senior year to include:

- Bond-price analysis
- PostgreSQL
- REST APIs
- More advanced fixed-income analytics
- Yield curve analysis
- Scenario analysis
- More robust testing
- Cloud deployment
- Quantitative analysis
## Run the current V1 ingestion workflow

Python 3.12 is supported. From the repository directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python database.py --year 2026
python database_test.py
python -m unittest discover -s tests -v
```

The importer defaults to the current year; use `--year` for another year and
`--database path/to/file.db` for a different SQLite file. It downloads Treasury's
2Y, 5Y, 10Y, and 30Y yields in percentage points. It validates the entire response
before writing: missing fields, invalid dates, duplicate dates, nonnumeric or
non-finite yields, and empty feeds fail the import. Negative yields are allowed.
Repeated imports update observations by date, including corrected yields, without
adding duplicates. Request and validation failures return a nonzero exit status.

In the managed cloud environment, dependencies are already installed in
`/workspace/.venvs/fixed-income-market-monitor`. Activate it with:

```bash
source /workspace/.venvs/fixed-income-market-monitor/bin/activate
```

Outbound HTTPS access to `home.treasury.gov` is required. If the cloud proxy returns
403, add that hostname to the environment's allowed domains, save the settings,
and retry the import. No Treasury API key is needed. Tests use local sample
responses and temporary databases, so they can run without Treasury access.

## Query yields and daily changes

After activating the Python environment and importing data:

```bash
python analytics.py
python analytics.py --start 2026-11-01 --end 2026-11-06 --limit 10
```

The report shows the latest five stored observations by default, all four yields,
changes in basis points, and the 10Y minus 2Y spread. One basis point is 0.01
percentage point: a move from 4.00% to 4.10% is +10 bp. A negative spread means
the 10Y yield is below the 2Y yield (an inverted curve).

Changes compare each date to the previous available stored observation, including
across weekends and holidays; gaps in imported history can span longer periods.
The first stored observation has no prior change (N/A). Date filters are inclusive
and retain the prior observation when calculating the first displayed change.
The report reads SQLite without downloading or changing data; rerun database.py
to refresh it. Use `--database` to query a different database.

For use in the dashboard, `analytics.get_yield_history()` returns chronological
records with yields, change fields such as `2Y_change_bp`, `previous_date`, and
`10Y_2Y_spread_bp`.

## Streamlit dashboard

From the repository directory, activate your environment, install the updated
requirements, and start the dashboard:

```bash
python -m pip install -r requirements.txt
python database.py --year 2026
python -m streamlit run app.py
```

The dashboard shows the latest yields in the selected range, their changes in
basis points, historical yield charts, and the 10Y–2Y spread. Use the sidebar to
choose dates and maturities, or download the selected history as CSV. It reads
`market_data.db` next to `app.py`. Run the importer again to fetch new Treasury
data, then click **Reload stored data**. The dashboard does not fetch data itself.

The latest date displayed is the latest stored observation, not a real-time quote.
Bond-price analysis is not implemented; current analytics cover Treasury yields.


## Movement alerts

The dashboard's sidebar includes a movement threshold (default: 10 basis points).
For the latest observation in the selected date range, alerts flag any of the four
maturities whose absolute change is **at least** that threshold. Both increases
and decreases count; for example, -12 bp triggers a 10 bp alert, as does +10 bp.
Changes compare against the previous stored observation, which can precede the
selected range or span a gap in history. Missing comparisons do not trigger alerts.

Alerts appear on screen when the dashboard runs or its controls change. They do
not send email, monitor in the background, or download new observations. Selecting
a historical date range evaluates historical movements. Refresh the database with
the importer and click **Reload stored data** to evaluate newer observations.


## V1 walkthrough

1. Run `python database.py --year 2026` to fetch and store observations.
2. Run it again; unchanged source data should leave the row count unchanged.
3. Run `python analytics.py` to inspect yields, changes, and the spread.
4. Start `python -m streamlit run app.py` and open the address shown by Streamlit
   when running on your own computer.
5. Adjust the date range and maturity selection to explore the charts.
6. Set the alert threshold to 1 bp to see movements flagged; raise it to reduce
   alerts. Comparisons use the previous stored observation, not necessarily yesterday.
7. Download the selected history as CSV.
8. Run `python -m unittest discover -s tests -v` to check ingestion, analytics,
   alerts, and dashboard behavior without downloading market data.

## Project files

| File | Purpose |
| --- | --- |
| `data_loader.py` | Download and validate Treasury XML |
| `database.py` | Import observations into SQLite |
| `analytics.py` | Query history and calculate yield changes and spreads |
| `alerts.py` | Identify movements meeting a basis-point threshold |
| `app.py` | Streamlit dashboard |
| `tests/` | Automated tests using sample data and temporary databases |

The SQLite database is generated locally and excluded from Git. After cloning,
install requirements and run the importer to populate your own database.
