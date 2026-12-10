"""Monte Carlo season odds.

Plays the same league many times with different seeds and summarises how
often each club wins the title, finishes in the top four or is relegated.

    python montecarlo.py --runs 5000 --seed 2024
"""

import argparse
import csv
import json
from pathlib import Path

from models import League

ROOT = Path(__file__).resolve().parent


def load_teams(path=ROOT / "data" / "teams.json"):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def season_odds(teams, runs=1000, seed=1):
    """Return one row per club, sorted by expected points."""
    stats = {
        name: {"points": 0, "position": 0, "title": 0, "top4": 0, "relegated": 0}
        for name in teams
    }
    for run in range(runs):
        league = League(teams, seed=seed + run)
        league.generate_fixtures()
        for pos, team in enumerate(league.simulate_season(), start=1):
            s = stats[team.name]
            s["points"] += team.points()
            s["position"] += pos
            s["title"] += pos == 1
            s["top4"] += pos <= 4
            s["relegated"] += pos >= 18

    rows = []
    for name, s in stats.items():
        rows.append({
            "team": name,
            "rating": teams[name],
            "expected_points": round(s["points"] / runs, 1),
            "expected_position": round(s["position"] / runs, 1),
            "title_pct": round(100 * s["title"] / runs, 1),
            "top4_pct": round(100 * s["top4"] / runs, 1),
            "relegation_pct": round(100 * s["relegated"] / runs, 1),
        })
    rows.sort(key=lambda r: r["expected_points"], reverse=True)
    return rows


def write_csv(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def plot(rows, path, runs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = [r["team"] for r in rows][::-1]
    fig, ax = plt.subplots(figsize=(10, 7), dpi=150)
    y = range(len(names))
    ax.barh(y, [r["top4_pct"] for r in rows][::-1], color="#9db4d6", label="Top four")
    ax.barh(y, [r["title_pct"] for r in rows][::-1], color="#1f3a5f", label="Title")
    ax.barh(y, [-r["relegation_pct"] for r in rows][::-1], color="#c0504d", label="Relegated")
    ax.set_yticks(list(y), names)
    ax.axvline(0, color="#333", lw=0.8)
    ax.set_xlabel("Share of simulated seasons (%), relegation shown to the left")
    ax.set_title(f"Season outcome probabilities from {runs:,} simulated seasons", loc="left")
    ax.legend(loc="lower right", frameon=False)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    plt.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--out", type=Path, default=ROOT / "outputs")
    parser.add_argument("--no-plot", action="store_true")
    args = parser.parse_args()

    rows = season_odds(load_teams(), runs=args.runs, seed=args.seed)
    write_csv(rows, args.out / "season_odds.csv")
    if not args.no_plot:
        plot(rows, args.out / "season_odds.png", args.runs)

    print(f"{'Team':<16}{'xPts':>6}{'Title%':>8}{'Top4%':>8}{'Rel%':>7}")
    for r in rows:
        print(f"{r['team']:<16}{r['expected_points']:>6}{r['title_pct']:>8}{r['top4_pct']:>8}{r['relegation_pct']:>7}")


if __name__ == "__main__":
    main()
