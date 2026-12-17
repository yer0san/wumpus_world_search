"""All drawing: the real world and the agent's knowledge of it."""


def _draw(size, symbol):
    """Lay out a grid, top row first.  `symbol(cell)` gives each cell's text."""
    return "\n".join(
        " ".join(f"{symbol((x, y)) or '.':<4}" for x in range(1, size + 1))
        for y in range(size, 0, -1))


def render_world(world, agent_cell=None):
    def symbol(cell):
        s = ""
        if cell == agent_cell:
            s += "A"
        if cell in world.pits:
            s += "P"
        if cell == world.wumpus:
            s += "W" if world.wumpus_alive else "w"
        if cell == world.gold and not world.gold_taken:
            s += "G"
        return s

    return _draw(world.size, symbol)


def render_knowledge(kb, agent_cell=None):
    wumpus = kb.known_wumpus()

    def symbol(cell):
        if cell == agent_cell:
            return "A"
        if cell in kb.visited:
            return "$"
        if kb.surely_pit(cell):
            return "P"
        if cell == wumpus:
            return "W"
        if kb.is_safe(cell):
            return "o"
        return "?"

    return _draw(kb.size, symbol)


def render_maps(world, kb, agent_cell):
    """Real world on the left, what the agent knows on the right."""
    left = render_world(world, agent_cell).splitlines()
    right = render_knowledge(kb, agent_cell).splitlines()
    width = len(left[0])
    rows = [f"    {'Real world':<{width}}    Agent's knowledge"]
    rows += [f"    {a:<{width}}    {b.rstrip()}" for a, b in zip(left, right)]
    return "\n" + "\n".join(rows) + "\n"
