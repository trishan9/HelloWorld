class Cache:
    def __init__(self, capacity, ttl, clock):
        self.capacity, self.ttl, self.clock, self.data = capacity, ttl, clock, {}

    def _live(self, key):
        return self.clock() - self.data[key][1] < self.ttl

    def get(self, key):
        if key not in self.data or not self._live(key):
            return None
        self.data[key] = entry = self.data.pop(key)
        return entry[0]

    def put(self, key, value):
        self.data.pop(key, None)
        if len(self.data) >= self.capacity:
            self.data = {k: v for k, v in self.data.items() if self._live(k)}
        if len(self.data) >= self.capacity:
            del self.data[next(iter(self.data))]
        self.data[key] = (value, self.clock())

    def __len__(self):
        return sum(self._live(k) for k in self.data)
