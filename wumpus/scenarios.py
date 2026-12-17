"""The two demonstration worlds and the random-world statistics."""

import random

from agent import WumpusAgent
from display import render_world
from grid import PIT_PROB
from world import WumpusWorld


def run_wumpus_world(trials=100, seed=2024):
    print("=" * 78)
    print("PART B - WUMPUS WORLD (knowledge-based logical agent)")
    print("=" * 78)
    print("Legend: A=agent P=pit W=Wumpus w=dead Wumpus G=gold  .=empty")
    print("Agent's map: $=visited o=proven safe P=proven pit W=proven Wumpus ?=unknown")
    print("Percepts: Breeze (next to a pit), Stench (next to the Wumpus),")
    print("          Glitter (gold is in this cell).")
    print("Scoring : -1 per action, -10 for the arrow, +1000 gold out, -1000 death\n")

    # ---- the classic textbook world (Russell & Norvig, Fig. 7.2) -------
    world = WumpusWorld(4, pits={(3, 1), (3, 3), (4, 4)},
                        wumpus=(1, 3), gold=(2, 3))
    print("Scenario 1 - the classic 4x4 world (y increases upwards):\n")
    print(render_world(world, agent_cell=(1, 1)), "\n")
    agent = WumpusAgent(world, verbose=True)
    outcome = agent.run()
    print(f"\nResult: {outcome.upper()} | score = {agent.score} | "
          f"actions = {agent.actions} | cells visited = "
          f"{len(agent.kb.visited)}/16\n")

    # ---- a world where the agent must use its arrow ---------------------
    world2 = WumpusWorld(4, pits={(3, 4), (4, 4)}, wumpus=(1, 2), gold=(3, 2))
    print("-" * 78)
    print("Scenario 2 - breeze/stench at the start: the agent has no safe move and must shoot:\n")
    print(render_world(world2, agent_cell=(1, 1)), "\n")
    agent2 = WumpusAgent(world2, verbose=True)
    outcome2 = agent2.run()
    print(f"\nResult: {outcome2.upper()} | score = {agent2.score} | "
          f"actions = {agent2.actions}\n")

    # ---- statistics over many random worlds -----------------------------
    rng = random.Random(seed)
    counts = {"success": 0, "died": 0, "gave up": 0}
    total_score = 0
    safe_only = {"success": 0, "died": 0, "gave up": 0}
    for _ in range(trials):
        w = WumpusWorld.random_world(4, PIT_PROB, rng)
        a = WumpusAgent(w, take_risks=True)
        counts[a.run()] += 1
        total_score += a.score
    rng = random.Random(seed)
    score_safe = 0
    for _ in range(trials):
        w = WumpusWorld.random_world(4, PIT_PROB, rng)
        a = WumpusAgent(w, take_risks=False)
        safe_only[a.run()] += 1
        score_safe += a.score

    print("-" * 78)
    print(f"Scenario 3 - {trials} random 4x4 worlds (pit probability {PIT_PROB}, seed={seed})")
    print(f"{'Strategy':<34}{'Gold+exit':>10}{'Died':>8}{'Gave up':>9}{'Avg score':>11}")
    print(f"{'Safe moves only (never gamble)':<34}{safe_only['success']:>10}"
          f"{safe_only['died']:>8}{safe_only['gave up']:>9}"
          f"{score_safe / trials:>11.1f}")
    print(f"{'Safe moves + calculated risks':<34}{counts['success']:>10}"
          f"{counts['died']:>8}{counts['gave up']:>9}"
          f"{total_score / trials:>11.1f}")
    print()
