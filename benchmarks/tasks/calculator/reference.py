import re


def evaluate(text):
    tokens = re.findall(r"\d+\.?\d*|\.\d+|\S", text)
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take():
        nonlocal pos
        pos += 1
        return tokens[pos - 1]

    def expr():
        value = term()
        while peek() in ("+", "-"):
            value = value + term() if take() == "+" else value - term()
        return value

    def term():
        value = unary()
        while peek() in ("*", "/"):
            if take() == "*":
                value *= unary()
            else:
                divisor = unary()
                if divisor == 0:
                    raise ValueError("division by zero")
                value /= divisor
        return value

    def unary():
        if peek() == "-":
            take()
            return -unary()
        return power()

    def power():
        base = atom()
        if peek() == "^":
            take()
            return base ** unary()
        return base

    def atom():
        token = peek()
        if token == "(":
            take()
            value = expr()
            if peek() != ")":
                raise ValueError("expected )")
            take()
            return value
        if token is None or not re.fullmatch(r"\d+\.?\d*|\.\d+", token):
            raise ValueError(f"unexpected {token!r}")
        return float(take())

    result = expr()
    if peek() is not None:
        raise ValueError(f"unexpected {peek()!r}")
    return result
