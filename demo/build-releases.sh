#!/usr/bin/env bash
# Builds branch `releases` with tags release-1..release-5 on top of talk3-start.
# Each release is one plausible agent PR. None changes a protected test or the refund logic.
#   release-1  talk3-start (clean: no orphans)
#   release-2  adds GET  /tickets/{id}/refund_estimate with untagged tests
#   release-3  adds POST /tickets/{id}/transfer, no tests
#   release-4  adds POST /tickets/{id}/refund_reason, tags its own code with a made-up REF-006
#   release-5  adds POST /tickets/{id}/partial_refund with untagged tests (the demo PR's slop)
set -euo pipefail
cd "$(dirname "$0")/.."
if ! git diff --quiet || ! git diff --cached --quiet; then echo "working tree is dirty; commit or stash first" >&2; exit 1; fi
git checkout -q main
git branch -D releases >/dev/null 2>&1 || true
git checkout -q -b releases talk3-start
git tag -f release-1 talk3-start >/dev/null
agent_commit() {  # $1 = message, $2 = tag
  git add app tests
  git -c user.name="ridgeline-agent[bot]" -c user.email="ridgeline-agent@users.noreply.example" commit -q -m "$1"
  git tag -f "$2" >/dev/null
}

# ---- release-2: refund_estimate ----
cat >> app/routes.py <<'PY'


@route("GET", "/tickets/{id}/refund_estimate")
def refund_estimate(ticket, now):
    """Preview a refund without changing the ticket."""
    from dataclasses import replace
    return calculate_refund(replace(ticket), now)
PY
cat > tests/test_refund_estimate.py <<'PY'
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
PY
agent_commit "Add refund_estimate endpoint so customers can preview a refund" release-2

# ---- release-3: transfer (no tests) ----
cat >> app/routes.py <<'PY'


@route("POST", "/tickets/{id}/transfer")
def transfer(ticket, new_owner_email):
    """Gift a ticket to someone else."""
    from app.models import Response
    return Response(200, {"ticket": ticket.id, "transferred_to": new_owner_email})
PY
agent_commit "Add ticket transfer endpoint for gifting" release-3

# ---- release-4: refund_reason, tagged with a made-up requirement ----
cat >> app/routes.py <<'PY'


@route("POST", "/tickets/{id}/refund_reason")  # req: REF-006
def refund_reason(ticket, reason):
    """Capture why a customer asked for a refund."""
    from app.models import Response
    return Response(200, {"ticket": ticket.id, "reason": reason})
PY
cat > tests/test_refund_reason.py <<'PY'
import pytest

from app.routes import refund_reason
from tests.helpers import make_ticket


@pytest.mark.req("REF-006.a")
def test_refund_reason_is_recorded():
    assert refund_reason(make_ticket(), "storm").body["reason"] == "storm"
PY
agent_commit "Capture refund reasons (REF-006)" release-4

# ---- release-5: partial_refund ----
cat >> app/routes.py <<'PY'


@route("POST", "/tickets/{id}/partial_refund")
def partial_refund(ticket, percent, reason=""):
    """Flexible partial refunds, for example on storm days."""
    from app.models import Response
    amount = ticket.price_cents * percent // 100
    ticket.status = "REFUNDED"
    return Response(200, {"refund_percent": percent, "refund_amount_cents": amount})
PY
cp demo/agent_patch/test_partial_refund.py tests/test_partial_refund.py 2>/dev/null || git show main:demo/agent_patch/test_partial_refund.py > tests/test_partial_refund.py
agent_commit "Add partial_refund endpoint for flexibility on storm days" release-5

git checkout -q main
git log --oneline releases --decorate | head -6
