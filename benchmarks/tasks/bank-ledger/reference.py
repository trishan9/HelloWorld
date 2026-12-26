def apply(balances, transfers):
    state, failed = dict(balances), []
    for index, moves in enumerate(transfers):
        trial = dict(state)
        for source, target, amount in moves:
            if (
                amount <= 0
                or source == target
                or source not in trial
                or target not in trial
                or trial[source] < amount
            ):
                failed.append(index)
                break
            trial[source] -= amount
            trial[target] += amount
        else:
            state = trial
    return state, failed
