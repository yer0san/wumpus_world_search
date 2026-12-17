"""SWEG4117 - search algorithms on a weighted grid.  Run: python main.py"""

from algorithms import (a_star, bfs, bidirectional, dfs, dls,
                        greedy_best_first, iddfs, ucs)
from common import timed
from display import print_header, print_result, print_table
from grid import GRID_LAYOUT, GridProblem

# (display name, function, extra arguments)
JOBS = [
    ("Breadth-First Search (BFS)", bfs, {}),
    ("Uniform Cost Search (UCS)", ucs, {}),
    ("Depth-First Search (DFS)", dfs, {}),
    ("Depth-Limited Search (limit=10)", dls, {"limit": 10}),
    ("Depth-Limited Search (limit=30)", dls, {"limit": 30}),
    ("Iterative Deepening DFS (IDDFS)", iddfs, {}),
    ("Bidirectional Search", bidirectional, {}),
    ("Best-First / Greedy Search", greedy_best_first, {}),
    ("A* Search", a_star, {}),
]


def main():
    problem = GridProblem(GRID_LAYOUT)
    print_header(problem)

    results = [timed(name, fn, problem, **kw) for name, fn, kw in JOBS]
    for result in results:
        print_result(problem, result)

    optimal = min(problem.path_cost(r.path) for r in results if r.found)
    print_table(problem, results, optimal)


if __name__ == "__main__":
    main()
