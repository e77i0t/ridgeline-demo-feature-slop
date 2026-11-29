import pytest

from app.routes import refund_reason
from tests.helpers import make_ticket


@pytest.mark.req("REF-006.a")
def test_refund_reason_is_recorded():
    assert refund_reason(make_ticket(), "storm").body["reason"] == "storm"
