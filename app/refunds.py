from datetime import datetime, time
from zoneinfo import ZoneInfo

from app.models import Response, Ticket

RESORT_TZ = ZoneInfo("America/Denver")
FIRST_LIFT = time(8, 30)
WINDOW_HOURS = 48


def hours_until_first_lift(ticket: Ticket, now: datetime) -> float:
    first_lift = datetime.combine(ticket.ski_date, FIRST_LIFT, tzinfo=RESORT_TZ)
    return (first_lift - now).total_seconds() / 3600


def calculate_refund(ticket: Ticket, now: datetime) -> Response:
    if ticket.kind == "season":
        return Response(409, {"error": "season_pass"})
    if ticket.status == "USED":
        return Response(409, {"error": "ticket_used"})
    if hours_until_first_lift(ticket, now) >= WINDOW_HOURS:
        ticket.status = "REFUNDED"
        return Response(200, {"refund_percent": 100,
                              "refund_amount_cents": ticket.price_cents})
    # Inside the window. Never reads the closures table.
    return Response(409, {"error": "outside_refund_window"})
