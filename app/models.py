from dataclasses import dataclass, field
from datetime import date


@dataclass
class Ticket:
    id: str
    ski_date: date
    price_cents: int
    status: str = "ACTIVE"  # ACTIVE | USED | REFUNDED
    kind: str = "day"       # day | season


@dataclass
class Response:
    status: int
    body: dict = field(default_factory=dict)
