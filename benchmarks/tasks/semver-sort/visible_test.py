from solution import sort_versions


def test_numbers():
    assert sort_versions(["1.10.0", "1.9.0"]) == ["1.9.0", "1.10.0"]


def test_prerelease():
    assert sort_versions(["1.0.0", "1.0.0-rc.1"]) == ["1.0.0-rc.1", "1.0.0"]
