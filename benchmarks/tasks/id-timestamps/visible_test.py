from solution import new_id


def test_version():
    assert new_id()[14] == "7"
