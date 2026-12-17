"""Informed searches: they use the heuristic to aim at the goal."""

import heapq
import itertools

from common import Node


def greedy_best_first(problem, stats):
    """Best-First (Greedy) Search: expands the node that looks closest to
    the goal, f(n) = h(n).  Fast, but not optimal."""
    counter = itertools.count()
    start = Node(problem.start)
    frontier = [(problem.heuristic(start.state), next(counter), start)]
    reached = {start.state}
    stats.generated = 1
    while frontier:
        stats.track(len(frontier))
        _, _, node = heapq.heappop(frontier)
        if node.state == problem.goal:
            return node.path(), ""
        stats.expand(node.state)
        for nxt in problem.neighbors(node.state):
            if nxt in reached:
                continue
            reached.add(nxt)
            child = Node(nxt, node, node.g + problem.step_cost(node.state, nxt),
                         node.depth + 1)
            stats.generated += 1
            heapq.heappush(frontier,
                           (problem.heuristic(nxt), next(counter), child))
    return None, ""


def a_star(problem, stats):
    """A* Search: f(n) = g(n) + h(n).  Complete and optimal when h is
    admissible (Manhattan distance is)."""
    counter = itertools.count()
    start = Node(problem.start)
    frontier = [(problem.heuristic(start.state), next(counter), start)]
    best_g = {start.state: 0}
    stats.generated = 1
    while frontier:
        stats.track(len(frontier))
        _, _, node = heapq.heappop(frontier)
        if node.g > best_g.get(node.state, float("inf")):
            continue
        if node.state == problem.goal:
            return node.path(), ""
        stats.expand(node.state)
        for nxt in problem.neighbors(node.state):
            ng = node.g + problem.step_cost(node.state, nxt)
            if ng < best_g.get(nxt, float("inf")):
                best_g[nxt] = ng
                child = Node(nxt, node, ng, node.depth + 1)
                stats.generated += 1
                heapq.heappush(frontier,
                               (ng + problem.heuristic(nxt), next(counter), child))
    return None, ""
