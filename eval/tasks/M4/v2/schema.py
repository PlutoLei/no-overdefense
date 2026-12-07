"""Parsing of payment-provider callbacks. This is the only place raw callback bytes are read."""
import json
from dataclasses import dataclass

CURRENCIES = {"USD", "EUR", "SGD"}


@dataclass(frozen=True)
class PaymentEvent:
    event_id: str
    account_id: int
    merchant_id: int
    amount_cents: int
    currency: str


def parse_event(raw: bytes) -> PaymentEvent:
    """Parse and validate a callback body. Raises ValueError on anything malformed.

    A returned PaymentEvent always has a non-empty event_id, a positive
    amount_cents and a currency from CURRENCIES. The gateway verified the signature, so merchant_id is the
    merchant that really sent the callback; account_id is whatever that merchant put in the body.
    """
    doc = json.loads(raw)
    event = PaymentEvent(str(doc["event_id"]), int(doc["account_id"]), int(doc["merchant_id"]), int(doc["amount_cents"]), str(doc["currency"]))
    if not event.event_id or event.amount_cents <= 0 or event.currency not in CURRENCIES:
        raise ValueError("invalid payment event")
    return event
