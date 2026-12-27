type Pairs[V] = list[tuple[str, V]]


class Registry[K: str, V]:
    def __init__(self):
        self._items: dict[K, V] = {}

    def add(self, key: K, value: V) -> None:
        if key in self._items:
            raise KeyError(key)
        self._items[key] = value

    def get(self, key: K, default: V | None = None) -> V | None:
        return self._items.get(key, default)

    def names(self) -> list[K]:
        return sorted(self._items)

    def pairs(self) -> Pairs[V]:
        return sorted(self._items.items(), key=lambda kv: kv[0])
