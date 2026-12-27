def split(total_cents, weights):
    whole = sum(weights)
    if not whole:
        raise ValueError("no weights")
    shares = [total_cents * w // whole for w in weights]
    left = total_cents - sum(shares)
    order = sorted(range(len(weights)), key=lambda i: (-(total_cents * weights[i] % whole), i))
    for i in order[:left]:
        shares[i] += 1
    return shares
