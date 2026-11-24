from app.refunds import calculate_refund
from app.status import resort_status
from app.models import Response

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


@route("POST", "/tickets/{id}/partial_refund")
def partial_refund(ticket, percent, reason=""):
    """Flexible partial refunds, for example on storm days."""
    amount = ticket.price_cents * percent // 100
    ticket.status = "REFUNDED"
    return Response(200, {"refund_percent": percent, "refund_amount_cents": amount})
