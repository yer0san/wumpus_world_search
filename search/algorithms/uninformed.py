"""Uninformed searches: they know nothing about where the goal is."""

import heapq
import itertools
from collections import deque

from common import Node


def bfs(problem, stats):
    """Breadth-First Search: expands the shallowest node first (FIFO queue).
    Optimal only when every step costs the same."""
    start = Node(problem.start)
    stats.generated = 1

    if start.state == problem.goal:
        return start.path(), ""

    frontier = deque([start])
    reached = {start.state}

    while frontier:
        stats.track(len(frontier))
        node = frontier.popleft()
        stats.expand(node.state)

        for nxt in problem.neighbors(node.state):
            if nxt in reached:
                continue
            child = Node(nxt, node, node.g + problem.step_cost(node.state, nxt),
                         node.depth + 1)
            stats.generated += 1
            if nxt == problem.goal:
                return child.path(), ""
            reached.add(nxt)
            frontier.append(child)
    return None, ""


def ucs(problem, stats):
    """Uniform Cost Search: expands the node with the lowest path cost g(n)
    first (priority queue).  Complete and optimal."""
    counter = itertools.count()
    start = Node(problem.start)
    frontier = [(0, next(counter), start)]
    best_g = {start.state: 0}
    stats.generated = 1
    while frontier:
        stats.track(len(frontier))
        g, _, node = heapq.heappop(frontier)
        if g > best_g.get(node.state, float("inf")):
            continue                         # stale queue entry
        if node.state == problem.goal:
            return node.path(), ""
        stats.expand(node.state)
        for nxt in problem.neighbors(node.state):
            ng = g + problem.step_cost(node.state, nxt)
            if ng < best_g.get(nxt, float("inf")):
                best_g[nxt] = ng
                child = Node(nxt, node, ng, node.depth + 1)
                stats.generated += 1
                heapq.heappush(frontier, (ng, next(counter), child))
    return None, ""


def dfs(problem, stats):
    """Depth-First Search: expands the deepest node first (LIFO stack).
    Uses little memory but is neither optimal nor guaranteed shortest."""
    frontier = [Node(problem.start)]
    explored = set()
    stats.generated = 1
    while frontier:
        stats.track(len(frontier))
        node = frontier.pop()
        if node.state in explored:
            continue
        if node.state == problem.goal:
            return node.path(), ""
        explored.add(node.state)
        stats.expand(node.state)
        # push in reverse so that the first move (Up) is tried first
        for nxt in reversed(list(problem.neighbors(node.state))):
            if nxt not in explored:
                stats.generated += 1
                frontier.append(Node(nxt, node,
                                     node.g + problem.step_cost(node.state, nxt),
                                     node.depth + 1))
    return None, ""


def _depth_limited(problem, limit, stats):
    """Core of Depth-Limited Search.  Returns (node | None, cutoff_flag).
    A state is re-expanded only if it is reached at a smaller depth,
    which keeps the search finite on a grid (graph-search version)."""
    frontier = [Node(problem.start)]
    best_depth = {}
    cutoff = False
    stats.generated += 1
    while frontier:
        stats.track(len(frontier))
        node = frontier.pop()
        if node.state == problem.goal:
            return node, cutoff
        if best_depth.get(node.state, float("inf")) <= node.depth:
            continue
        best_depth[node.state] = node.depth
        if node.depth >= limit:
            cutoff = True
            continue
        stats.expand(node.state)
        for nxt in reversed(list(problem.neighbors(node.state))):
            stats.generated += 1
            frontier.append(Node(nxt, node,
                                 node.g + problem.step_cost(node.state, nxt),
                                 node.depth + 1))
    return None, cutoff


def dls(problem, stats, limit=30):
    """Depth-Limited Search: DFS that never goes deeper than `limit`.
    Returns 'cutoff' when the limit was too small."""
    node, cutoff = _depth_limited(problem, limit, stats)
    if node:
        return node.path(), f"limit={limit}"
    return None, f"limit={limit}: " + ("cutoff (limit too small)" if cutoff
                                       else "no solution")


def iddfs(problem, stats, max_depth=100):
    """Iterative Deepening DFS: runs DLS with limit 0, 1, 2, ... .
    Combines the low memory of DFS with the completeness of BFS."""
    for limit in range(max_depth + 1):
        node, cutoff = _depth_limited(problem, limit, stats)
        if node:
            return node.path(), f"solution found at depth limit {limit}"
        if not cutoff:
            break
    return None, ""


def bidirectional(problem, stats):
    """Bidirectional Search: two BFS searches, one from the start and one
    from the goal, until their frontiers meet."""
    if problem.start == problem.goal:
        return [problem.start], ""
    parent_f, parent_b = {problem.start: None}, {problem.goal: None}
    dist_f, dist_b = {problem.start: 0}, {problem.goal: 0}
    front_f, front_b = deque([problem.start]), deque([problem.goal])
    stats.generated = 2
    best, meet = float("inf"), None

    def expand_layer(frontier, parent, dist, other_dist, backward=False):
        nonlocal best, meet
        for _ in range(len(frontier)):
            cur = frontier.popleft()
            stats.expand(cur, backward)
            for nxt in problem.neighbors(cur):
                if nxt in dist:
                    continue
                dist[nxt] = dist[cur] + 1
                parent[nxt] = cur
                stats.generated += 1
                frontier.append(nxt)
                if nxt in other_dist and dist[nxt] + other_dist[nxt] < best:
                    best, meet = dist[nxt] + other_dist[nxt], nxt

    while front_f and front_b:
        stats.track(len(front_f) + len(front_b))
        if len(front_f) <= len(front_b):
            expand_layer(front_f, parent_f, dist_f, dist_b)
        else:
            expand_layer(front_b, parent_b, dist_b, dist_f, backward=True)
        if meet is not None:
            break
    if meet is None:
        return None, ""
    left, cur = [], meet
    while cur is not None:
        left.append(cur)
        cur = parent_f[cur]
    right, cur = [], parent_b[meet]
    while cur is not None:
        right.append(cur)
        cur = parent_b[cur]
    return left[::-1] + right, f"frontiers met at {meet}"
