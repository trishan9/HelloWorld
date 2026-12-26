class Money:
    def __init__(self, amount, currency):
        if amount < 0:
            raise ValueError("negative amount")
        self._amount, self._currency = amount, currency

    amount = property(lambda self: self._amount)
    currency = property(lambda self: self._currency)

    def __replace__(self, /, **changes):
        return type(self)(**{"amount": self.amount, "currency": self.currency, **changes})
