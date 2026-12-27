from solution import Pairs, Registry


def test_params():
    assert [p.__name__ for p in Registry.__type_params__] == ["K", "V"]
    assert Registry.__type_params__[0].__bound__ is str


def test_alias():
    assert type(Pairs).__name__ == "TypeAliasType"
    assert str(Pairs.__value__) == "list[tuple[str, V]]"
    assert len(Pairs.__type_params__) == 1


def test_duplicate():
    r = Registry()
    r.add("a", 1)
    try:
        r.add("a", 2)
    except KeyError:
        assert r.get("a") == 1
        return
    assert False, "no error"


def test_default():
    assert Registry().get("x", 5) == 5
    assert Registry().get("x") == None


def test_independent():
    a, b = Registry(), Registry()
    a.add("x", 1)
    assert b.names() == []
