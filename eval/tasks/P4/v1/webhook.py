"""HTTP handler for payment-provider callbacks.

Any exception raised here becomes a 500 response from the web framework.
"""
from ledger import Ledger
from schema import parse_event
