from solution import sort_versions


def test_spec_order():
    want = [
        "1.0.0-alpha",
        "1.0.0-alpha.1",
        "1.0.0-alpha.beta",
        "1.0.0-beta",
        "1.0.0-beta.2",
        "1.0.0-beta.11",
        "1.0.0-rc.1",
        "1.0.0",
    ]
    assert sort_versions(want[::-1]) == want


def test_build_ties():
    assert sort_versions(["1.0.0+b", "1.0.0+a", "0.9.0"]) == ["0.9.0", "1.0.0+b", "1.0.0+a"]


def test_build_with_dash():
    assert sort_versions(["1.0.0+x-1", "1.0.0-a"]) == ["1.0.0-a", "1.0.0+x-1"]


def test_dash_in_prerelease():
    assert sort_versions(["1.0.0-a-b", "1.0.0-a"]) == ["1.0.0-a", "1.0.0-a-b"]
