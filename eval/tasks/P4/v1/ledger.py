"""Account ledger."""


class LedgerUnavailable(Exception):
    pass


class Ledger:
    def credit(self, account_id: int, amount_cents: int, currency: str) -> None:
        """Add money to an account. Raises LedgerUnavailable when the store is down."""
        raise NotImplementedError

    def first_time(self, event_id: str) -> bool:
        """Record event_id atomically. Returns False when it was recorded before."""
        raise NotImplementedError
