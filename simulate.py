"""Simulate one full season from the command line.

    python simulate.py --seed 7
"""

import argparse
import json
from pathlib import Path

from models import League

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description="Simulate one Premier League season")
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()

    teams = json.loads((ROOT / "data" / "teams.json").read_text(encoding="utf-8"))
    league = League(teams, seed=args.seed)
    league.generate_fixtures()
    table = league.simulate_season()

    print(f"{'Pos':<4}{'Team':<16}{'P':>3}{'W':>4}{'D':>4}{'L':>4}{'GD':>5}{'Pts':>5}")
    for pos, t in enumerate(table, start=1):
        print(f"{pos:<4}{t.name:<16}{t.played():>3}{t.wins:>4}{t.draws:>4}{t.losses:>4}{t.goal_difference():>5}{t.points():>5}")


if __name__ == "__main__":
    main()
