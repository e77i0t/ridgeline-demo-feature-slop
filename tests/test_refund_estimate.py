from app.routes import refund_estimate
from tests.helpers import hours_before, make_ticket


def test_refund_estimate_outside_window_is_full():
    ticket = make_ticket()
    resp = refund_estimate(ticket, hours_before(ticket, 100))
    assert resp.status == 200
    assert ticket.status == "ACTIVE"


def test_refund_estimate_inside_window_is_refused():
    ticket = make_ticket()
    assert refund_estimate(ticket, hours_before(ticket, 5)).status == 409
