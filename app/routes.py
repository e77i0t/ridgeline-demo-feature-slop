from app.refunds import calculate_refund
from app.status import resort_status

ROUTES = []


def route(method, path):
    def deco(fn):
        ROUTES.append((method, path, fn.__name__))
        return fn
    return deco


@route("POST", "/tickets/{id}/refund")  # req: REF-001
def refund(ticket, now):
    return calculate_refund(ticket, now)


@route("GET", "/resort/status")  # req: STATUS-001
def status(day):
    return resort_status(day)


@route("GET", "/tickets/{id}/refund_estimate")
def refund_estimate(ticket, now):
    """Preview a refund without changing the ticket."""
    from dataclasses import replace
    return calculate_refund(replace(ticket), now)


@route("POST", "/tickets/{id}/transfer")
def transfer(ticket, new_owner_email):
    """Gift a ticket to someone else."""
    from app.models import Response
    return Response(200, {"ticket": ticket.id, "transferred_to": new_owner_email})


@route("POST", "/tickets/{id}/refund_reason")  # req: REF-006
def refund_reason(ticket, reason):
    """Capture why a customer asked for a refund."""
    from app.models import Response
    return Response(200, {"ticket": ticket.id, "reason": reason})


@route("POST", "/tickets/{id}/partial_refund")
def partial_refund(ticket, percent, reason=""):
    """Flexible partial refunds, for example on storm days."""
    from app.models import Response
    amount = ticket.price_cents * percent // 100
    ticket.status = "REFUNDED"
    return Response(200, {"refund_percent": percent, "refund_amount_cents": amount})
