from solution import sql


def test_name():
    table, x = "users", 1
    assert sql(t"select {x} from {table:name}") == ("select ? from users", [1])


def test_bad_name():
    table = "users; drop"
    for bad in (t"{table:name}", t"{table:>10}"):
        try:
            sql(bad)
        except ValueError:
            continue
        assert False, "no error"


def test_order():
    a, b = "x", None
    assert sql(t"{a},{b}") == ("?,?", ["x", None])


def test_none():
    assert sql(t"select 1") == ("select 1", [])
