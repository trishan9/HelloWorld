import heapq


class Median:
    def __init__(self):
        self.low, self.high = [], []

    def add(self, x):
        heapq.heappush_max(self.low, x)
        heapq.heappush(self.high, heapq.heappop_max(self.low))
        if len(self.high) > len(self.low):
            heapq.heappush_max(self.low, heapq.heappop(self.high))

    def value(self):
        if not self.low:
            raise ValueError("no numbers")
        if len(self.low) > len(self.high):
            return self.low[0]
        return (self.low[0] + self.high[0]) / 2
