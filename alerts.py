"""Threshold alerts for changes between stored Treasury observations."""

import math

from analytics import MATURITIES


def get_movement_alerts(record, threshold_bp=10.0):
    """Return all maturities whose absolute change meets a positive threshold.

    A missing comparison produces no alert. This evaluates supplied stored data;
    it does not fetch data, monitor continuously, or send notifications.
    """
    if not math.isfinite(threshold_bp) or threshold_bp <= 0:
        raise ValueError("Alert threshold must be a finite positive number.")
    alerts = []
    for maturity in MATURITIES:
        change = record.get(f"{maturity}_change_bp")
        if change is not None and math.isfinite(change) and abs(change) >= threshold_bp:
            alerts.append({
                "date": record["date"],
                "previous_date": record.get("previous_date"),
                "maturity": maturity,
                "change_bp": change,
                "direction": "rose" if change > 0 else "fell",
            })
    return alerts
