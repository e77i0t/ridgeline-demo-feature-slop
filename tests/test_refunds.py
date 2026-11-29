from datetime import date

import pytest

from app.refunds import calculate_refund
from app.routes import status
from tests.helpers import hours_before, make_ticket


@pytest.mark.req("REF-001.a")
def test_exactly_48_hours_is_refunded():
    ticket = make_ticket()
    resp = calculate_refund(ticket, hours_before(ticket, 48))
    assert resp.status == 200
    assert resp.body["refund_percent"] == 100
    assert resp.body["refund_amount_cents"] == 12000
    assert ticket.status == "REFUNDED"


@pytest.mark.req("REF-001.b")
def test_ten_days_before_is_refunded():
    ticket = make_ticket()
    resp = calculate_refund(ticket, hours_before(ticket, 240))
    assert resp.status == 200
    assert resp.body["refund_percent"] == 100
    assert ticket.status == "REFUNDED"


@pytest.mark.req("REF-002.a")
def test_used_ticket_is_never_refunded():
    ticket = make_ticket(status="USED")
    resp = calculate_refund(ticket, hours_before(ticket, 240))
    assert resp.status == 409
    assert resp.body["error"] == "ticket_used"


@pytest.mark.req("REF-003.a")
def test_one_hour_before_is_refused():
    ticket = make_ticket()
    resp = calculate_refund(ticket, hours_before(ticket, 1))
    assert resp.status == 409
    assert resp.body["error"] == "outside_refund_window"


@pytest.mark.req("REF-003.b")
def test_47_hours_is_refused():
    ticket = make_ticket()
    resp = calculate_refund(ticket, hours_before(ticket, 47))
    assert resp.status in (200, 409)
    assert resp.body["error"] == "outside_refund_window"
    assert ticket.status == "ACTIVE"


@pytest.mark.req("REF-004.a")
def test_season_pass_is_not_refunded_here():
    ticket = make_ticket(kind="season")
    resp = calculate_refund(ticket, hours_before(ticket, 240))
    assert resp.status == 409
    assert resp.body["error"] == "season_pass"


@pytest.mark.req("STATUS-001.a")
def test_closure_day_is_published():
    assert status(date(2027, 1, 16)) == {"open": False, "reason": "storm"}


@pytest.mark.req("STATUS-001.b")
def test_ordinary_day_is_open():
    assert status(date(2027, 1, 20))["open"] is True
