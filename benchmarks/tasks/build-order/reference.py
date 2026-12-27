import heapq


def build_order(deps):
    needs = {task: set(wanted) for task, wanted in deps.items()}
    users = {}
    for task, wanted in list(needs.items()):
        for need in wanted:
            needs.setdefault(need, set())
            users.setdefault(need, []).append(task)
    ready = [t for t, wanted in needs.items() if not wanted]
    heapq.heapify(ready)
    order = []
    while ready:
        task = heapq.heappop(ready)
        order.append(task)
        for user in users.get(task, ()):
            needs[user].discard(task)
            if not needs[user]:
                heapq.heappush(ready, user)
    if len(order) != len(needs):
        raise ValueError("dependency cycle")
    return order
