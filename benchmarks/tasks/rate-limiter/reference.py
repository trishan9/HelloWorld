class Limiter:
    def __init__(self, limit, window):
        self.limit, self.window, self.calls = limit, window, {}

    def _recent(self, user, now):
        self.calls[user] = [t for t in self.calls.get(user, []) if now - t < self.window]
        return self.calls[user]

    def allow(self, user, now):
        recent = self._recent(user, now)
        if len(recent) >= self.limit:
            return False
        recent.append(now)
        return True

    def retry_after(self, user, now):
        recent = self._recent(user, now)
        if len(recent) < self.limit:
            return 0
        return recent[-self.limit] + self.window - now
