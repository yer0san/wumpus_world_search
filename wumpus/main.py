"""
SWEG4117 - Introduction to Artificial Intelligence
Addis Ababa Science and Technology University (AASTU)
College of Engineering - Department of Software Engineering
Instructor: Mr. Tesfaye Meshu

Group members
    Yerosan Bekele   ETS1449/16
    Yitbarek Yonas   ETS1465/16
    Yibeltal Marie   ETS1453/16
    Yisak Asrat      ETS1458/16

Assignment: Search Algorithms and the Wumpus World
--------------------------------------------------
PART B - Wumpus World
    A knowledge-based (logical) agent that perceives breeze / stench /
    glitter, stores the percepts in a knowledge base, uses logical
    inference (model checking) to decide which cells are safe, and then
    grabs the gold and returns to the exit.

Run:
    python main.py                 # run the Wumpus World
    python main.py --trials 200    # more random Wumpus worlds
    python main.py --seed 7        # different random seed
"""

import argparse

from scenarios import run_wumpus_world


def main():
    parser = argparse.ArgumentParser(description="SWEG4117 Wumpus World")
    parser.add_argument("--trials", type=int, default=100,
                        help="number of random Wumpus worlds (default 100)")
    parser.add_argument("--seed", type=int, default=2024)
    args = parser.parse_args()
    run_wumpus_world(args.trials, args.seed)


if __name__ == "__main__":
    main()