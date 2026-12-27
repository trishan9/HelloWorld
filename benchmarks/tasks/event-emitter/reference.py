class Emitter:
    def __init__(self):
        self.listeners = {}

    def _add(self, name, fn, once):
        entry = (object(), fn, once)
        self.listeners.setdefault(name, []).append(entry)
        return lambda: self._remove(name, entry)

    def _remove(self, name, entry):
        self.listeners[name] = [e for e in self.listeners[name] if e[0] is not entry[0]]

    def on(self, name, fn):
        return self._add(name, fn, False)

    def once(self, name, fn):
        return self._add(name, fn, True)

    def emit(self, name, *args):
        batch = list(self.listeners.get(name, ()))
        for entry in batch:
            if entry[2]:
                self._remove(name, entry)
        for _, fn, _ in batch:
            fn(*args)
        return len(batch)
