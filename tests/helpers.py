from datetime import date, datetime, timedelta

from app.models import Ticket
from app.refunds import FIRST_LIFT, RESORT_TZ


def make_ticket(kind="day", status="ACTIVE", ski_date=date(2027, 1, 16)):
    return Ticket(id="T-1", ski_date=ski_date, price_cents=12000, status=status, kind=kind)


def hours_before(ticket, hours):
    first_lift = datetime.combine(ticket.ski_date, FIRST_LIFT, tzinfo=RESORT_TZ)
    return first_lift - timedelta(hours=hours)
