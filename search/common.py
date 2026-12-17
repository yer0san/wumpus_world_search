"""Data structures shared by all the algorithms."""

import time


class Node:
    """A search-tree node."""
    __slots__ = ("state", "parent", "g", "depth")

    def __init__(self, state, parent=None, g=0, depth=0):
        self.state = state
        self.parent = parent
        self.g = g
        self.depth = depth

    def path(self):
        node, out = self, []
        while node:
            out.append(node.state)
            node = node.parent
        return out[::-1]


class Stats:
    """Counters used to compare the algorithms."""

    def __init__(self):
        self.expanded = 0
        self.generated = 0
        self.max_frontier = 0
        self.visited = set()        # cells expanded (from the start)
        self.visited_back = set()   # cells expanded from the goal (bidirectional)

    def expand(self, state, backward=False):
        """Count an expansion and remember which cell it was."""
        self.expanded += 1
        (self.visited_back if backward else self.visited).add(state)

    def track(self, frontier_size):
        self.max_frontier = max(self.max_frontier, frontier_size)


class Result:
    def __init__(self, name, path, stats, seconds, note=""):
        self.name = name
        self.path = path
        self.found = path is not None
        self.stats = stats
        self.ms = seconds * 1000
        self.note = note


def timed(name, fn, problem, **kw):
    stats = Stats()
    t0 = time.perf_counter()
    path, note = fn(problem, stats, **kw)
    return Result(name, path, stats, time.perf_counter() - t0, note)
