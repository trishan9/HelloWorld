from solution import build_order


def test_simple():
    assert build_order({"app": ["lib"], "lib": ["core"]}) == ["core", "lib", "app"]
