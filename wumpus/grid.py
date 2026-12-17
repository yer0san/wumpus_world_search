"""Geometry and constants shared by the world, the knowledge base and the agent.

Coordinates are (x, y), 1-indexed.  x = column, y = row, (1,1) = start.
Directions: 0 = North (y+1), 1 = East (x+1), 2 = South (y-1), 3 = West (x-1)
"""

DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]
DIR_NAMES = ["North", "East", "South", "West"]
PIT_PROB = 0.2      # chance that any cell other than (1,1) holds a pit


def inside(cell, size):
    return 1 <= cell[0] <= size and 1 <= cell[1] <= size


def neighbors(cell, size):
    return [(cell[0] + dx, cell[1] + dy) for dx, dy in DIRS
            if inside((cell[0] + dx, cell[1] + dy), size)]


def all_cells(size):
    return [(x, y) for x in range(1, size + 1) for y in range(1, size + 1)]
