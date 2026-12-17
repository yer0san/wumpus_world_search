"""The agent's knowledge: what it has perceived and what follows from it."""

import itertools

from grid import PIT_PROB, all_cells, neighbors


class KnowledgeBase:
    """Propositional knowledge base of the agent.

    Symbols:   P(x,y) = 'there is a pit in (x,y)'
               W(x,y) = 'the Wumpus is in (x,y)'
    Rules (the physics of the world):
               B(x,y) <=> P(a) or P(b) ...   for neighbours a, b of (x,y)
               S(x,y) <=> W(a) or W(b) ...   for neighbours a, b of (x,y)
    Facts : the percepts the agent has actually observed.

    Inference is done by MODEL CHECKING: we enumerate every assignment of
    pits to the 'frontier' cells (unvisited cells next to a visited one),
    keep the assignments that agree with all percepts, and a cell is
    entailed safe if it holds a pit in NONE of the consistent models.
    For risk estimates each model is weighted by how likely its pit layout
    is, so `models` and `pit_in` hold probability mass, not counts.
    """

    def __init__(self, size):
        self.size = size
        self.visited = set()
        self.breeze = {}
        self.stench = {}
        self.no_wumpus = set()          # cells cleared by a missed arrow
        self.wumpus_alive = True
        self._cache = None

    def tell(self, cell, percept):
        self.visited.add(cell)
        self.breeze[cell] = percept["breeze"]
        self.stench[cell] = percept["stench"]
        self._cache = None

    def tell_arrow(self, scream, ray):
        if scream:
            self.wumpus_alive = False
        else:
            self.no_wumpus.update(ray)
        self._cache = None

    # ------------------------ inference ------------------------------
    def _infer(self):
        if self._cache is not None:
            return self._cache
        frontier = sorted({n for v in self.visited for n in neighbors(v, self.size)
                           if n not in self.visited})
        index = {c: i for i, c in enumerate(frontier)}
        constraints = []
        for v in self.visited:
            vars_ = [index[n] for n in neighbors(v, self.size) if n in index]
            constraints.append((vars_, self.breeze[v]))

        models = 0
        pit_in = {c: 0 for c in frontier}
        for bits in itertools.product((False, True), repeat=len(frontier)):
            if all(any(bits[i] for i in vs) == b for vs, b in constraints):
                # a layout with k pits among n cells has prior p^k (1-p)^(n-k)
                k = sum(bits)
                weight = PIT_PROB ** k * (1 - PIT_PROB) ** (len(bits) - k)
                models += weight
                for c, i in index.items():
                    if bits[i]:
                        pit_in[c] += weight

        wumpus = set()
        if self.wumpus_alive:
            for w in all_cells(self.size):
                if w in self.visited or w in self.no_wumpus:
                    continue
                if all(self.stench[v] == (w in neighbors(v, self.size))
                       for v in self.visited):
                    wumpus.add(w)
        self._cache = (frontier, models, pit_in, wumpus)
        return self._cache

    def pit_safe(self, cell):
        frontier, models, pit_in, _ = self._infer()
        return cell in self.visited or (cell in pit_in and
                                        models > 0 and pit_in[cell] == 0)

    def wumpus_safe(self, cell):
        if not self.wumpus_alive:
            return True
        return cell not in self._infer()[3]

    def is_safe(self, cell):
        return self.pit_safe(cell) and self.wumpus_safe(cell)

    def surely_pit(self, cell):
        frontier, models, pit_in, _ = self._infer()
        return cell in pit_in and models > 0 and pit_in[cell] == models

    def risk(self, cell):
        """Estimated probability of dying if we step on `cell`."""
        frontier, models, pit_in, wumpus = self._infer()
        p_pit = (pit_in[cell] / models if models and cell in pit_in
                 else PIT_PROB)
        p_w = (1 / len(wumpus)) if (cell in wumpus and wumpus) else 0.0
        return p_pit + p_w - p_pit * p_w

    def wumpus_candidates(self):
        return set(self._infer()[3])

    def known_wumpus(self):
        c = self.wumpus_candidates()
        return next(iter(c)) if len(c) == 1 else None
