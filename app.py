"""Streamlit dashboard for stored US Treasury yields."""

from datetime import date
from pathlib import Path
import sqlite3

import pandas as pd
import streamlit as st

from analytics import MATURITIES, get_yield_history
from alerts import get_movement_alerts

st.set_page_config(page_title="Fixed-Income Market Monitor", page_icon="📈", layout="wide")
st.title("Fixed-Income Market Monitor")
st.caption("US Treasury yields • 2, 5, 10 and 30 years • Source: US Department of the Treasury")

DATABASE = Path(__file__).with_name("market_data.db")
try:
    history = get_yield_history(DATABASE)
except sqlite3.Error:
    st.info("No readable yield database found. Run `python database.py` to import Treasury data, then reload this page.")
    st.stop()
if not history:
    st.info("No observations stored yet. Run `python database.py`, then reload this page.")
    st.stop()

st.sidebar.header("Explore history")
minimum = date.fromisoformat(history[0]["date"])
maximum = date.fromisoformat(history[-1]["date"])
date_range = st.sidebar.date_input("Date range", value=(minimum, maximum), min_value=minimum, max_value=maximum)
selected = st.sidebar.multiselect("Maturities", MATURITIES, default=list(MATURITIES))
threshold = st.sidebar.number_input("Movement alert threshold (bp)", min_value=0.1, value=10.0, step=1.0)
st.sidebar.button("Reload stored data")
st.sidebar.caption("To fetch new observations, run `python database.py`. Reload reads the local database.")
if len(date_range) != 2:
    st.info("Select both a start date and an end date.")
    st.stop()
start, end = date_range
records = [r for r in history if start.isoformat() <= r["date"] <= end.isoformat()]
if not records:
    st.info("No observations in this date range. Try a wider range.")
    st.stop()

latest = records[-1]
st.subheader(f"Latest in selected range · {latest['date']}")
st.caption(f"Latest stored observation: {maximum}. Changes compare with the previous stored observation ({latest['previous_date'] or 'unavailable'}), which may precede the selected range.")
for column, maturity in zip(st.columns(4), MATURITIES):
    value = latest[maturity]
    change = latest[f"{maturity}_change_bp"]
    column.metric(f"{maturity} Treasury", "N/A" if value is None else f"{value:.2f}%",
                  delta=None if change is None else f"{change:+.2f} bp", delta_color="off")

st.subheader("Movement alerts")
st.caption(f"All four maturities on {latest['date']}, compared with {latest['previous_date'] or 'no prior observation'}. Flags absolute changes of at least {threshold:g} bp. These are on-screen alerts for stored data; historical date selections show historical alerts.")
alerts = get_movement_alerts(latest, threshold)
if alerts:
    for alert in alerts:
        st.warning(f"{alert['maturity']} yield {alert['direction']} {abs(alert['change_bp']):.2f} bp — meets the {threshold:g} bp threshold.")
elif all(latest[f"{m}_change_bp"] is None for m in MATURITIES):
    st.info("No previous yields available to evaluate movement alerts.")
else:
    st.success("No available yield changes meet the selected threshold.")

frame = pd.DataFrame(records)
frame["date"] = pd.to_datetime(frame["date"])
frame = frame.set_index("date")
st.subheader("Historical yields")
if selected:
    st.line_chart(frame[selected], y_label="Yield (%)")
else:
    st.info("Select at least one maturity to show the yield chart.")

st.subheader("10-year minus 2-year spread")
spread = latest["10Y_2Y_spread_bp"]
st.metric("Latest spread", "N/A" if spread is None else f"{spread:+.2f} bp")
st.caption("Below zero indicates an inverted curve: the 10-year yield is lower than the 2-year yield. One basis point (bp) = 0.01 percentage point.")
st.line_chart(frame[["10Y_2Y_spread_bp"]].rename(columns={"10Y_2Y_spread_bp": "10Y–2Y"}), y_label="Spread (bp)")

st.subheader("Observations and changes")
st.caption("Yield columns are percentages; change and spread columns are basis points. Changes use consecutive stored observations, including across weekends or gaps. Missing comparisons display as empty values.")
st.dataframe(frame.sort_index(ascending=False), width="stretch")
st.download_button("Download selected history (CSV)", frame.to_csv().encode("utf-8"),
                   file_name="treasury_yields.csv", mime="text/csv")
