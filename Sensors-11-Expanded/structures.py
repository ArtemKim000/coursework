"""Sliding windows. Input values are integer hundredths of a degree."""

from collections import deque


def check_capacity(capacity):
    if type(capacity) is not int or capacity < 1:
        raise ValueError("Capacity must be a positive integer")


class NaiveWindow:
    def __init__(self, capacity):
        check_capacity(capacity)
        self.capacity = capacity
        self.values = []

    def add(self, value):
        self.values.append(value)
        if len(self.values) > self.capacity:
            self.values.pop(0)

    def query(self):
        return sum(self.values), max(self.values, default=None)


class RingBuffer:
    def __init__(self, capacity):
        check_capacity(capacity)
        self.capacity = capacity
        self.values = [0] * capacity
        self.next_index = 0
        self.count = 0
        self.total = 0

    def add(self, value):
        if self.count == self.capacity:
            self.total -= self.values[self.next_index]
        else:
            self.count += 1
        self.values[self.next_index] = value
        self.total += value
        self.next_index = (self.next_index + 1) % self.capacity

    def query(self):
        current = (self.values if self.count == self.capacity
                   else self.values[:self.count])
        return self.total, max(current, default=None)


class SegmentTree:
    def __init__(self, capacity):
        check_capacity(capacity)
        self.capacity = capacity
        self.leaf_count = 1
        while self.leaf_count < capacity:
            self.leaf_count *= 2
        self.sums = [0] * (2 * self.leaf_count)
        self.maximums = [float("-inf")] * (2 * self.leaf_count)
        self.next_index = 0
        self.count = 0

    def add(self, value):
        index = self.leaf_count + self.next_index
        self.sums[index] = value
        self.maximums[index] = value
        while index > 1:
            index //= 2
            self.sums[index] = self.sums[2*index] + self.sums[2*index+1]
            self.maximums[index] = max(
                self.maximums[2*index], self.maximums[2*index+1])
        self.next_index = (self.next_index + 1) % self.capacity
        self.count = min(self.count + 1, self.capacity)

    def query(self):
        return self.sums[1], self.maximums[1] if self.count else None


class FenwickTree:
    """The tree maintains sums; maximum is found by scanning values."""

    def __init__(self, capacity):
        check_capacity(capacity)
        self.capacity = capacity
        self.values = [0] * capacity
        self.tree = [0] * (capacity + 1)
        self.next_index = 0
        self.count = 0

    def add(self, value):
        difference = value - self.values[self.next_index]
        self.values[self.next_index] = value
        index = self.next_index + 1
        while index <= self.capacity:
            self.tree[index] += difference
            index += index & -index
        self.next_index = (self.next_index + 1) % self.capacity
        self.count = min(self.count + 1, self.capacity)

    def prefix_sum(self, end):
        if not 0 <= end <= self.capacity:
            raise ValueError("Prefix boundary is out of range")
        total = 0
        while end > 0:
            total += self.tree[end]
            end -= end & -end
        return total

    def query(self):
        current = (self.values if self.count == self.capacity
                   else self.values[:self.count])
        return self.prefix_sum(self.capacity), max(current, default=None)


class DequeWindow:
    """Library baseline: bounded deque, direct sum and maximum."""

    def __init__(self, capacity):
        check_capacity(capacity)
        self.values = deque(maxlen=capacity)

    def add(self, value):
        self.values.append(value)

    def query(self):
        return sum(self.values), max(self.values, default=None)


ALGORITHMS = {"naive": NaiveWindow, "ring": RingBuffer,
              "segment": SegmentTree, "fenwick": FenwickTree,
              "deque": DequeWindow}
