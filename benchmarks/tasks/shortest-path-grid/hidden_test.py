from solution import steps


def test_blocked():
    assert steps(["S#E"]) == -1
    assert steps(["SAE"]) == -1


def test_around():
    assert steps(["S#E", "...", "###"]) == 4


def test_two_keys():
    assert steps(["b.S.a", "##.##", "##A##", "##B##", "##E##"]) == 12


def test_detour_cheaper():
    assert steps(["SA.E", ".###", "a###"]) == 7


def test_key_behind_its_door():
    assert steps(["SAaE"]) == -1
