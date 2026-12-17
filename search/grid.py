"""The problem: a weighted grid. No searching or printing happens here."""

# Grid layout.  S = start, G = goal, '#' = wall (blocked),
# '.' = normal cell (step cost 1), '~' = mud (step cost 3).
GRID_LAYOUT = [
    "S.........",
    ".~~~~~~~~#",
    ".~~~~~~~~.",
    ".~~~~~~~~.",
    ".~~#~~#~~.",
    ".~~~~~~~~.",
    ".#######~.",
    ".........#",
    ".#######..",
    "........#G",
]

# Move order is fixed so every run gives the same, repeatable result:
# Up, Right, Down, Left   (row, column)
MOVES = [(-1, 0), (0, 1), (1, 0), (0, -1)]


class GridProblem:
    """A path-finding problem on a 2-D grid with different terrain costs."""

    def __init__(self, layout):
        self.layout = layout
        self.rows = len(layout)
        self.cols = len(layout[0])
        self.cost = {}          # cost of ENTERING a cell
        self.walls = set()
        for r, line in enumerate(layout):
            for c, ch in enumerate(line):
                if ch == "#":
                    self.walls.add((r, c))
                    continue
                self.cost[(r, c)] = 3 if ch == "~" else 1
                if ch == "S":
                    self.start = (r, c)
                elif ch == "G":
                    self.goal = (r, c)

    def neighbors(self, state):
        r, c = state
        for dr, dc in MOVES:
            nxt = (r + dr, c + dc)
            if nxt in self.cost:        # inside grid and not a wall
                yield nxt

    def step_cost(self, _from, to):
        return self.cost[to]

    def heuristic(self, state):
        """Manhattan distance - admissible and consistent because the
        cheapest possible step costs 1."""
        return abs(state[0] - self.goal[0]) + abs(state[1] - self.goal[1])

    def path_cost(self, path):
        return sum(self.step_cost(a, b) for a, b in zip(path, path[1:]))
