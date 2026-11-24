"""Closure days, written by ops and read by the lift-status page.

The refund code never reads this table. That is the gap the demo discovers.
"""
from datetime import date

CLOSURES = {
    date(2027, 1, 16): "storm",
}


def is_closed(day: date) -> bool:
    return day in CLOSURES
