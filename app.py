import json
from functools import lru_cache
from pathlib import Path

from flask import Flask, redirect, render_template, request, url_for

from models import League
from montecarlo import season_odds

ROOT = Path(__file__).resolve().parent
app = Flask(__name__)

with open(ROOT / "data" / "teams.json", "r", encoding="utf-8") as f:
    TEAMS = json.load(f)

league = League(TEAMS)
league.generate_fixtures()


@lru_cache(maxsize=8)
def cached_odds(runs, seed):
    return season_odds(TEAMS, runs=runs, seed=seed)


@app.route("/")
def welcome():
    return render_template("welcome.html", next_week=league.current_week + 1)


@app.route("/teams")
def teams():
    return render_template("team.html", teams=league.teams)


@app.route("/fixture/<int:week>")
def fixture(week):
    if week > League.WEEKS:
        return redirect(url_for("standings"))
    fixtures = league.get_fixtures(week - 1)
    return render_template("fixture.html", fixtures=fixtures, week=week)


@app.route("/simulate/<int:week>")
def simulate(week):
    # play any skipped weeks first so the table always matches the calendar
    while league.current_week < min(week, League.WEEKS):
        league.simulate_week(league.current_week)
    return redirect(url_for("results", week=week))


@app.route("/results/<int:week>")
def results(week):
    results = league.get_results(week - 1)
    end_of_season = week == League.WEEKS
    return render_template("results.html", results=results, week=week, end_of_season=end_of_season)


@app.route("/standings")
def standings():
    table = league.get_standings()
    end_of_season = league.current_week == League.WEEKS
    return render_template("standings.html", standings=table,
                           current_week=league.current_week, end_of_season=end_of_season)


@app.route("/promoted")
def promoted():
    promoted_teams = league.get_promoted_teams()
    return render_template("promoted.html", promoted=promoted_teams, relegated=league.relegated)


@app.route("/next_season")
def next_season():
    league.next_season()
    return redirect(url_for("standings"))


@app.route("/odds")
def odds():
    runs = min(max(request.args.get("runs", 1000, type=int), 100), 5000)
    seed = request.args.get("seed", 1, type=int)
    return render_template("odds.html", rows=cached_odds(runs, seed), runs=runs, seed=seed)


if __name__ == "__main__":
    app.run(debug=True)
