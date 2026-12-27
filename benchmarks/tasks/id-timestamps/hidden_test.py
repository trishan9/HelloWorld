import time

from solution import created_ms, new_id


def test_time():
    now = time.time() * 1000
    assert (abs(created_ms(new_id()) - now) < 2000) == True


def test_known():
    assert created_ms("017f22e2-79b0-7cc3-98c4-dc0c0c07398f") == 1645557742000


def test_sorted():
    ids = [new_id() for _ in range(200)]
    assert ids == sorted(ids)


def test_bad():
    for text in ("nope", "9b2f1c1e-6a55-4c63-9f0e-2f6f1f3a7b11"):
        try:
            created_ms(text)
        except ValueError:
            continue
        assert False, text
