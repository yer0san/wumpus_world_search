"""Everything that prints: grids, per-algorithm reports, comparison table."""

RULE = "-" * 78
BANNER = "=" * 78


def render(problem, path=None, visited=(), visited_back=()):
    """Draw the grid.  Priority: S/G, then path, then visited, then terrain."""
    path_cells = set(path or [])
    lines = []
    for r in range(problem.rows):
        row = []
        for c in range(problem.cols):
            cell = (r, c)
            ch = problem.layout[r][c]
            if ch not in "SG":
                if cell in path_cells:
                    ch = "*"
                elif cell in visited:
                    ch = "$"
                elif cell in visited_back:
                    ch = "%"
            row.append(ch)
        lines.append(" ".join(row))
    return "\n".join(lines)


def side_by_side(left, right, gap=8):
    return "\n".join(f"  {a}{' ' * gap}{b}"
                     for a, b in zip(left.splitlines(), right.splitlines()))


def print_header(problem):
    print(BANNER)
    print("SEARCH ALGORITHMS ON A WEIGHTED GRID")
    print(BANNER)
    print(f"Grid {problem.rows}x{problem.cols}   start={problem.start}   "
          f"goal={problem.goal}")
    print("S=start  G=goal  #=wall  .=cost 1  ~=mud (cost 3)")
    print("*=final path  $=visited (expanded) but not on the path")
    print("%=visited by the search from the goal (bidirectional only)\n")
    print(render(problem), "\n")


def print_result(problem, r):
    print(RULE)
    print(r.name)
    cells = len(r.stats.visited | r.stats.visited_back)
    counts = f"Nodes expanded: {r.stats.expanded} ({cells} different cells)"
    if r.found:
        print(f"  Path length: {len(r.path) - 1} moves | "
              f"Path cost: {problem.path_cost(r.path)} | {counts}")
    else:
        print(f"  No path returned. {counts}")
    if r.note:
        print(f"  Note: {r.note}")
    result_grid = render(problem, r.path, r.stats.visited, r.stats.visited_back)
    width = len(result_grid.splitlines()[0])
    print(f"\n  {'Original':<{width}}{' ' * 8}Search")
    print(side_by_side(render(problem), result_grid))


def print_table(problem, results, optimal):
    print("\n" + BANNER)
    print("COMPARISON TABLE")
    print(BANNER)
    head = (f"{'Algorithm':<34}{'Moves':>6}{'Cost':>6}{'Expanded':>10}"
            f"{'Generated':>11}{'MaxFront':>9}{'ms':>8}  Optimal")
    print(head)
    print("-" * len(head))
    for r in results:
        if r.found:
            cost = problem.path_cost(r.path)
            moves, verdict = len(r.path) - 1, "Yes" if cost == optimal else "No"
        else:
            cost, moves, verdict = "-", "-", "No path (cutoff)"
        print(f"{r.name:<34}{moves:>6}{cost:>6}"
              f"{r.stats.expanded:>10}{r.stats.generated:>11}"
              f"{r.stats.max_frontier:>9}{r.ms:>8.2f}  {verdict}")
    print(f"\nOptimal path cost on this grid = {optimal}\n")
