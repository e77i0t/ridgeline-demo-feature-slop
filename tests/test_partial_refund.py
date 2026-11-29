from app.routes import partial_refund
from tests.helpers import make_ticket


def test_partial_refund_half():
    resp = partial_refund(make_ticket(), 50)
    assert resp.status == 200
    assert resp.body["refund_amount_cents"] == 6000


def test_partial_refund_zero():
    resp = partial_refund(make_ticket(), 0)
    assert resp.body["refund_amount_cents"] == 0


def test_partial_refund_full():
    resp = partial_refund(make_ticket(), 100)
    assert resp.body["refund_amount_cents"] == 12000
