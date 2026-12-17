"""The decisions: explore, shoot, take a risk or leave."""

from collections import deque

from display import render_knowledge, render_maps
from grid import DIR_NAMES, DIRS, all_cells, neighbors
from knowledge_base import KnowledgeBase


class WumpusAgent:
    """Logical agent that explores using only what its KB can prove."""

    def __init__(self, world, verbose=False, take_risks=True):
        self.world = world
        self.kb = KnowledgeBase(world.size)
        self.pos, self.dir = (1, 1), 1          # start at (1,1) facing East
        self.has_gold = False
        self.arrow = True
        self.score = 0
        self.actions = 0
        self.outcome = "running"
        self.verbose = verbose
        self.take_risks = take_risks
        self.log = []
        self.last_map = None

    def say(self, msg):
        self.log.append(msg)
        if self.verbose:
            print(msg)

    def act(self, cost=1):
        self.actions += 1
        self.score -= cost

    # --------------------------- movement ----------------------------
    def face(self, target):
        want = DIRS.index((target[0] - self.pos[0], target[1] - self.pos[1]))
        diff = (want - self.dir) % 4
        turns = {0: 0, 1: 1, 2: 2, 3: 1}[diff]
        for _ in range(turns):
            self.act()
        if turns:
            self.say(f"    turn {'x%d ' % turns if turns > 1 else ''}"
                     f"-> now facing {DIR_NAMES[want]}")
        self.dir = want

    def move_to(self, cell):
        """Step into an adjacent cell. Returns False if the agent dies."""
        self.face(cell)
        self.act()
        self.pos = cell
        self.say(f"    move forward -> {cell}")
        if self.world.deadly(cell):
            what = "a pit" if cell in self.world.pits else "the Wumpus"
            self.say(f"    *** The agent fell into / met {what} at {cell} and DIED ***")
            self.score -= 1000
            self.outcome = "died"
            return False
        return True

    def perceive(self):
        p = self.world.percept(self.pos)
        shown = [k for k, v in p.items() if v] or ["none"]
        before = {c for c in self.all_cells() if self.kb.is_safe(c)}
        self.kb.tell(self.pos, p)
        after = {c for c in self.all_cells() if self.kb.is_safe(c)}
        self.say(f"  At {self.pos}: percepts = {shown}")
        new = sorted(after - before - self.kb.visited)
        if new:
            self.say(f"    KB infers new safe cells: {new}")
        pits = [c for c in self.all_cells()
                if c not in self.kb.visited and self.kb.surely_pit(c)]
        if pits:
            self.say(f"    KB proves pits at: {pits}")
        w = self.kb.known_wumpus()
        if w:
            self.say(f"    KB proves the Wumpus is at {w}")
        if self.verbose:
            self.show_map()
        return p

    def show_map(self):
        """Draw the maps, but only when the agent has learned something."""
        knowledge = render_knowledge(self.kb)
        if knowledge != self.last_map:
            self.last_map = knowledge
            self.say(render_maps(self.world, self.kb, self.pos))

    def all_cells(self):
        return all_cells(self.world.size)

    # --------------------------- planning ----------------------------
    def route(self, goal_test, allowed):
        """BFS over `allowed` cells from the current position.
        Returns the list of cells to walk (excluding the current cell)."""
        frontier = deque([self.pos])
        parent = {self.pos: None}
        while frontier:
            cur = frontier.popleft()
            if cur != self.pos and goal_test(cur):
                path = []
                while cur != self.pos:
                    path.append(cur)
                    cur = parent[cur]
                return path[::-1]
            for n in neighbors(cur, self.world.size):
                if n not in parent and allowed(n):
                    parent[n] = cur
                    frontier.append(n)
        return None

    def walk(self, path):
        for cell in path:
            if not self.move_to(cell):
                return False
        return True

    def go_home_and_climb(self):
        if self.pos != (1, 1):
            path = self.route(lambda c: c == (1, 1),
                              lambda c: c in self.kb.visited)
            if path is None or not self.walk(path):
                return
        self.act()
        if self.has_gold:
            self.score += 1000
            self.outcome = "success"
            self.say("  CLIMB out of the cave WITH the gold (+1000).")
        else:
            self.outcome = "gave up"
            self.say("  CLIMB out of the cave without the gold.")

    def try_shoot(self):
        """When no safe move exists, try to kill the Wumpus."""
        if not self.arrow:
            return False
        cands = self.kb.wumpus_candidates()
        if not cands or not self.kb.wumpus_alive:
            return False
        # shoot from a visited cell that is next to a candidate cell
        for target in sorted(cands):
            for shooter in neighbors(target, self.world.size):
                if shooter in self.kb.visited:
                    path = self.route(lambda c, s=shooter: c == s,
                                      lambda c: c in self.kb.visited) \
                        if self.pos != shooter else []
                    if path is None:
                        continue
                    self.say(f"  No safe move left -> shooting arrow at "
                             f"candidate Wumpus cell {target} from {shooter}")
                    if not self.walk(path):
                        return True
                    self.face(target)
                    self.act(cost=11)             # 1 action + 10 for the arrow
                    self.arrow = False
                    scream, ray = self.world.shoot(self.pos, self.dir)
                    self.kb.tell_arrow(scream, ray)
                    self.say("    SCREAM heard - the Wumpus is dead." if scream
                             else f"    No scream - cells {ray} contain no Wumpus.")
                    return True
        return False

    # ----------------------------- main loop -------------------------
    def run(self, max_steps=200):
        self.say(f"Start: agent at (1,1) facing East.  Gold is somewhere in the cave.")
        for _ in range(max_steps):
            p = self.perceive()
            if p["glitter"] and not self.has_gold:
                self.act()
                self.world.gold_taken = True
                self.has_gold = True
                self.say(f"  GRAB the gold at {self.pos}.  Heading back to (1,1).")
            if self.has_gold:
                self.go_home_and_climb()
                break

            # 1) nearest unvisited cell the KB can PROVE safe
            path = self.route(
                lambda c: c not in self.kb.visited and self.kb.is_safe(c),
                lambda c: c in self.kb.visited or self.kb.is_safe(c))
            if path:
                self.say(f"  Plan: go to proven-safe cell {path[-1]}")
                if not self.walk(path):
                    break
                continue

            # 2) try to remove the Wumpus with the arrow
            if self.try_shoot():
                if self.outcome == "died":
                    break
                continue

            # 3) accept a calculated risk (lowest estimated death probability)
            if self.take_risks:
                options = [c for c in self.all_cells()
                           if c not in self.kb.visited
                           and not self.kb.surely_pit(c)
                           and any(n in self.kb.visited
                                   for n in neighbors(c, self.world.size))]
                if options:
                    target = min(options, key=lambda c: (self.kb.risk(c), c))
                    self.say(f"  No safe move -> taking a RISK on {target} "
                             f"(estimated danger {self.kb.risk(target):.0%})")
                    path = self.route(lambda c, t=target: c == t,
                                      lambda c: c in self.kb.visited or c == target)
                    if path and self.walk(path):
                        continue
                    break

            # 4) nothing else to do: leave the cave
            self.say("  No acceptable move -> give up and leave.")
            self.go_home_and_climb()
            break
        return self.outcome
