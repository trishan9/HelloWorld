from solution import build_order


def test_alphabetical():
    assert build_order({"z": [], "a": ["m"], "b": []}) == ["b", "m", "a", "z"]


def test_empty():
    assert build_order({}) == []


def test_duplicate_needs():
    assert build_order({"b": ["a", "a"]}) == ["a", "b"]


def test_cycle():
    for deps in ({"a": ["b"], "b": ["a"]}, {"a": ["a"]}, {"x": [], "a": ["b"], "b": ["a"]}):
        try:
            build_order(deps)
        except ValueError as exc:
            assert ("cycle" in str(exc)) == True
        else:
            assert False, "no error"


def test_long_chain():
    n = 3000
    order = build_order({f"{i:05}": [f"{i + 1:05}"] for i in range(n)})
    assert order[0] == f"{n:05}"
