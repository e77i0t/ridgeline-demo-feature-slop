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
