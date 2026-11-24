from datetime import date

from app.closures import CLOSURES, is_closed


def resort_status(day: date) -> dict:
    if is_closed(day):
        return {"open": False, "reason": CLOSURES[day]}
    return {"open": True, "reason": None}
