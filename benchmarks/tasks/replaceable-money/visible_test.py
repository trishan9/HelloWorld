import copy

from solution import Money


def test_replace():
    m = copy.replace(Money(5, "EUR"), amount=7)
    assert (m.amount, m.currency) == (7, "EUR")
