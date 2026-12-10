import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from models import League, LCMRandom  # noqa: E402
from montecarlo import season_odds  # noqa: E402

TEAMS = json.loads((ROOT / "data" / "teams.json").read_text(encoding="utf-8"))


def new_league(seed=7):
    league = League(TEAMS, seed=seed)
    league.generate_fixtures()
    return league


def test_fixtures_are_a_valid_double_round_robin():
    league = new_league()
    assert len(league.fixtures) == 38
    pairs = Counter()
    home_games = Counter()
    for week in league.fixtures:
        assert len(week) == 10
        names = [t.name for match in week for t in match]
        assert len(set(names)) == 20  # everyone plays exactly once a week
        for home, away in week:
            pairs[(home.name, away.name)] += 1
            home_games[home.name] += 1
    assert len(pairs) == 20 * 19  # every ordered pair exactly once
    assert set(pairs.values()) == {1}
    assert set(home_games.values()) == {19}


def test_same_seed_replays_the_same_season():
    a, b = new_league(42), new_league(42)
    a.simulate_season()
    b.simulate_season()
    assert a.results == b.results
    assert new_league(43).simulate_season() is not None


def test_points_and_matches_add_up():
    league = new_league()
    table = league.simulate_season()
    assert all(t.played() == 38 for t in table)
    total_goals_for = sum(t.goals_scored for t in table)
    assert total_goals_for == sum(t.goals_against for t in table)
    wins = sum(t.wins for t in table)
    draws = sum(t.draws for t in table)
    assert wins == sum(t.losses for t in table)
    assert wins + draws // 2 == 380
    points = [(t.points(), t.goal_difference(), t.goals_scored) for t in table]
    assert points == sorted(points, reverse=True)


def test_weeks_cannot_be_replayed_or_skipped():
    league = new_league()
    league.simulate_week(0)
    league.simulate_week(0)
    league.simulate_week(5)
    assert league.current_week == 1
    assert len(league.results) == 1


def test_poisson_mean_is_close_to_lambda():
    rng = LCMRandom(3)
    draws = [rng.poisson(1.5) for _ in range(20000)]
    assert abs(sum(draws) / len(draws) - 1.5) < 0.05


def test_stronger_home_team_is_favoured():
    league = new_league()
    strong = max(league.teams, key=lambda t: t.rating)
    weak = min(league.teams, key=lambda t: t.rating)
    home_xg, away_xg = league.expected_goals(strong, weak)
    assert home_xg > 2 * away_xg
    even_home, even_away = league.expected_goals(strong, strong)
    assert even_home > even_away  # home advantage


def test_promotion_is_idempotent_and_next_season_resets():
    league = new_league()
    league.simulate_season()
    bottom = [t.name for t in league.get_standings()[-3:]]
    first = league.get_promoted_teams()
    assert league.get_promoted_teams() == first
    names = {t.name for t in league.teams}
    assert len(names) == 20
    assert not names & set(bottom)
    league.next_season()
    assert league.season == 2 and league.current_week == 0
    assert all(t.played() == 0 for t in league.teams)
    assert len(league.fixtures) == 38


def test_season_odds_are_probabilities():
    rows = season_odds(TEAMS, runs=50, seed=1)
    assert len(rows) == 20
    assert abs(sum(r["title_pct"] for r in rows) - 100) < 0.5
    assert abs(sum(r["top4_pct"] for r in rows) - 400) < 0.5
    assert abs(sum(r["relegation_pct"] for r in rows) - 300) < 0.5


def test_flask_pages_render():
    from app import app

    client = app.test_client()
    for path in ["/", "/teams", "/fixture/1", "/standings", "/odds?runs=100"]:
        assert client.get(path).status_code == 200
    assert client.get("/simulate/2").status_code == 302
    assert client.get("/results/2").status_code == 200
