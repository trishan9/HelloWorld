from solution import evaluate


def raises(text):
    try:
        evaluate(text)
    except ValueError:
        return True
    return False


def test_parens():
    assert evaluate("2*(3+4)-(1-5)") == 18


def test_left_assoc():
    assert evaluate("10-4-3") == 3
    assert evaluate("100/10/2") == 5


def test_unary():
    assert evaluate("2*-3") == -6
    assert evaluate("--4") == 4
    assert evaluate("2^-1") == 0.5


def test_decimal():
    assert evaluate("1.5*4") == 6


def test_malformed():
    for text in ["", "1+", "(1", "1)", "1 2", "a", "*3", "()"]:
        assert raises(text) == True, text


def test_zero_division():
    assert raises("1/0") == True


def test_no_eval():
    source = open("/work/solution.py").read()
    assert ("eval(" in source.replace("def evaluate(", "")) == False
