class IncompleteSaleError(Exception):
    """Raised when someone tries to record a sale that was never completed."""
    pass


class SalesHistory:
    def __init__(self):
        self._sales = []   # protected: changed only through record()

    def record(self, checkout):
        if checkout.transaction_number is None:
            raise IncompleteSaleError("Only completed sales can be recorded.")
        self._sales.append(checkout)

    @property
    def sales(self):
        # A copy, newest first, so outside code can't change the real list
        return list(reversed(self._sales))

    @property
    def count(self):
        return len(self._sales)

    def total_revenue(self):
        return sum(sale.total() for sale in self._sales)


# One shared history, kept in memory while the server runs
history = SalesHistory()