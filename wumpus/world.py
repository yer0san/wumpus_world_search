"""The environment.  The agent only learns about it through percepts."""

import random

from grid import DIRS, PIT_PROB, all_cells, inside, neighbors


class WumpusWorld:
    """The environment: pits, one Wumpus, one pile of gold."""

    def __init__(self, size=4, pits=(), wumpus=(1, 3), gold=(2, 3)):
        self.size = size
        self.pits = set(pits)
        self.wumpus = wumpus
        self.wumpus_alive = True
        self.gold = gold
        self.gold_taken = False

    def percept(self, cell):
        nb = neighbors(cell, self.size)
        return {
            "breeze": any(n in self.pits for n in nb),
            "stench": self.wumpus_alive and
                      (self.wumpus in nb or self.wumpus == cell),
            "glitter": cell == self.gold and not self.gold_taken,
        }

    def deadly(self, cell):
        return cell in self.pits or (self.wumpus_alive and cell == self.wumpus)

    def shoot(self, cell, direction):
        """Fire the arrow from `cell`. Returns (scream, cells_on_the_ray)."""
        dx, dy = DIRS[direction]
        ray, cur = [], (cell[0] + dx, cell[1] + dy)
        while inside(cur, self.size):
            ray.append(cur)
            cur = (cur[0] + dx, cur[1] + dy)
        if self.wumpus_alive and self.wumpus in ray:
            self.wumpus_alive = False
            return True, ray
        return False, ray

    @staticmethod
    def random_world(size=4, pit_prob=PIT_PROB, rng=random):
        cells = [c for c in all_cells(size) if c != (1, 1)]
        pits = {c for c in cells if rng.random() < pit_prob}
        free = [c for c in cells if c not in pits]
        return WumpusWorld(size, pits, rng.choice(free), rng.choice(free))
