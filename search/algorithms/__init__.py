"""Search algorithms. Each takes (problem, stats) and returns (path, note)."""

from .informed import a_star, greedy_best_first
from .uninformed import bfs, bidirectional, dfs, dls, iddfs, ucs
