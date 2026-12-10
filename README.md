# EPL Simulator: A Seeded Monte Carlo Football Season

EPL Simulator plays out a full 38-week English Premier League season in the browser. Each of the 20 clubs has a strength rating, every match is decided by a seeded random draw weighted by those ratings plus home advantage, and the app shows fixtures, week-by-week results, the live table and relegation with promotion from a pool of Championship clubs. It is a small Flask app, but the core is a simulation model: probability-weighted outcomes, a hand-written random number generator and reproducible runs.

**Role focus:** Simulation and Probabilistic Modelling | **Stack:** Python, Flask, Jinja2, HTML, CSS, JavaScript

## Key results

| What | Result |
|---|---|
| Season model | 20 clubs, 380 fixtures across 38 weeks, each club playing once per week, home and away |
| Randomness | Linear congruential generator (a = 1,664,525, c = 1,013,904,223, m = 2^32) written from scratch, so every season replays exactly from its seed |
| Match model | Outcome weighted by club strength (0.22 to 0.78) plus a 0.2 home advantage; scoreline range depends on the strength gap |
| League rules | Table ranked by points, then goal difference, then goals scored; bottom three relegated and three clubs promoted |
| Delivery | Seven-page Flask web app and a command-line script that simulates a full season in one run |

## The problem

League tables feel inevitable once a season ends, but each match is a probability, not a certainty. This project asks how a season plays out when every result is drawn from the teams' relative strength, and makes that process visible week by week. Writing the random number generator by hand, rather than using `random`, shows exactly where the randomness comes from and makes runs reproducible.

## How the simulation works

1. **Ratings.** `data/teams.json` holds a strength rating between 0 and 1 for each club (for example Man City 0.78, Arsenal 0.75, Burnley 0.28).
2. **Fixtures.** All 380 home and away pairs are created, shuffled with the seeded generator (Fisher-Yates), and placed into 38 weeks so no club plays twice in a week.
3. **Matches.** The home side gets +0.2 on its rating. The stronger side is the favoured winner, and the gap between ratings sets how many goals are likely and how wide the margin can be, so mismatches produce bigger scorelines.
4. **Table.** Wins, draws, losses and goals update after every week; the table sorts by points, goal difference and goals scored.
5. **Season end.** The bottom three are relegated and replaced by three clubs drawn from a Championship pool.

## How to run

```powershell
git clone https://github.com/Elijjjaaaahhhhh/EPL_Simulator.git
cd EPL_Simulator
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
flask run
```

Open `http://127.0.0.1:5000/` and step through the season. To simulate a whole season in the terminal instead, run `python simulate.py`.

## Project structure

```text
EPL_Simulator/
|-- app.py            # Flask routes: welcome, teams, fixtures, simulate, results, standings, promoted
|-- models.py         # LCM generator, Team and League (fixtures, match model, table, promotion)
|-- simulate.py       # full season from the command line
|-- data/             # team ratings, fixtures and standings
|-- templates/        # page templates
`-- static/           # CSS and JavaScript
```

## Limitations

- Ratings are set by hand rather than estimated from historical results; a natural next step is fitting them from past seasons (for example with a Poisson goals model).
- Each match is one draw, so the app shows a single possible season rather than a distribution of outcomes. Running many seeds and summarising title and relegation odds would turn it into a full Monte Carlo study.
- The multi-season mode that adjusts ratings between seasons is experimental.
- This was a 2024 learning project.

## About the author

Built by **Chidera Elijah Ibeh**, a Business Intelligence Analyst in Lagos working across SQL, Python, Power BI and Microsoft Fabric.

| Certification | Earned | Credential |
|---|---|---|
| Microsoft Certified: Fabric Data Engineer Associate (DP-700) | December 2026 | [Verify](https://learn.microsoft.com/en-us/users/elijahibeh-1354/credentials/certification/fabric-data-engineer-associate?tab=credentials-tab) |
| Microsoft Certified: Fabric Analytics Engineer Associate (DP-600) | November 2026 | [Verify](https://learn.microsoft.com/en-us/users/elijahibeh-1354/credentials/certification/fabric-analytics-engineer-associate?tab=credentials-tab) |
| Microsoft Certified: Machine Learning Operations Engineer Associate (AI-300) | October 2026 | [Verify](https://learn.microsoft.com/en-us/users/elijahibeh-1354/credentials/certification/operationalizing-machine-learning-and-generative-ai-solutions?tab=credentials-tab) |

[Portfolio](https://chidera-portfolio-rose.vercel.app/) | [LinkedIn](https://www.linkedin.com/in/elijah-ibeh) | [GitHub](https://github.com/Elijjjaaaahhhhh)
