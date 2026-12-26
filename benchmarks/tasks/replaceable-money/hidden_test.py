import copy

from solution import Money


def test_original_kept():
    a = Money(5, "EUR")
    copy.replace(a, amount=7)
    assert a.amount == 5


def test_validation():
    for change, error in (({"amount": -1}, ValueError), ({"colour": 1}, TypeError)):
        try:
            copy.replace(Money(5, "EUR"), **change)
        except error:
            continue
        assert False, change


def test_readonly():
    try:
        Money(5, "EUR").amount = 6
    except AttributeError:
        return
    assert False, "writable"


def test_subclass():
    class Tip(Money):
        pass

    assert type(copy.replace(Tip(1, "EUR"), currency="USD")).__name__ == "Tip"
