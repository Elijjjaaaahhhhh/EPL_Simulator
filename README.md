# EPL Simulator: Monte Carlo Season Odds for the Premier League

EPL Simulator models a 38-week Premier League season and asks how it might end. Goals in every match are drawn from Poisson distributions driven by team ratings and home advantage, using a random number generator written from scratch so every run can be replayed from its seed. You can play one season week by week in a Flask web app, or simulate thousands of seasons to get each club's chance of winning the title, making the top four or going down.

**Role focus:** Simulation and Probabilistic Modelling | **Stack:** Python, Flask, Jinja2, matplotlib, pytest, GitHub Actions

![Season outcome probabilities](docs/assets/season-odds.png)

## Key results

| What | Result |
|---|---|
| Match model | Poisson goals with means set by the rating gap and a 1.25x home-advantage ratio |
| Realism check | Across 200 simulated seasons (76,000 matches): **2.89 goals per match**, 45.1% home wins, 22.1% draws, 32.8% away wins |
| Season odds | 2,000 simulated seasons: Man City win the title 42.0% of the time (81.6 expected points), Sheffield United go down 87.3% of the time |
| Reproducibility | Hand-written linear congruential generator; the same seed replays the same season result for result |
| Quality | 9 automated tests (fixture validity, scoring, determinism, Poisson mean, odds, web pages) run on every push |

Ratings are hand-set inputs in `data/teams.json`, so the odds show what follows from those ratings rather than a prediction of a real season.

## The problem

A final league table looks inevitable, but every match in it was uncertain. One simulated season shows one possible story; thousands of them show the range of stories and how likely each is. That turns "who will win the league?" into a question with a probability attached, which is the same reasoning used in risk, demand and capacity modelling.

## How the model works

1. **Ratings.** Each club has a rating between 0 and 1 (Man City 0.78 down to Sheffield United 0.22).
2. **Fixtures.** A double round robin built with the circle method: 38 weeks, every club plays once a week, meets every other club home and away, and gets exactly 19 home games. The team order is shuffled by seed, so each seed gives a different calendar.
3. **Expected goals.** For a match, `home_xg = 1.35 x sqrt(1.25) x exp(3 x gap / 2)` and `away_xg = 1.35 / sqrt(1.25) x exp(-3 x gap / 2)`, where `gap` is home rating minus away rating. Equal teams give the home side about 25% more expected goals.
4. **Scores.** Each side's goals are drawn from a Poisson distribution with that mean (Knuth's method), using the seeded generator.
5. **Table.** Ranked by points, then goal difference, then goals scored.
6. **Season turnover.** The bottom three are relegated and three Championship clubs come up with ratings between 0.25 and 0.40. Ratings then move 20% of the way back to the league mean, with a little noise, before the next season.
7. **Monte Carlo.** `montecarlo.py` plays the season N times with seeds `seed, seed+1, ...` and reports expected points, expected position and title, top-four and relegation percentages.

## Season odds (2,000 seasons, seed 1)

| Club | Expected points | Title | Top four | Relegated |
|---|---:|---:|---:|---:|
| Man City | 81.6 | 42.0% | 92.8% | 0.0% |
| Arsenal | 78.9 | 26.2% | 87.7% | 0.0% |
| Man United | 76.1 | 14.6% | 77.3% | 0.0% |
| Liverpool | 75.1 | 11.8% | 72.8% | 0.0% |
| Tottenham | 70.5 | 4.7% | 46.8% | 0.0% |
| ... | | | | |
| Luton Town | 31.9 | 0.0% | 0.0% | 61.8% |
| Burnley | 31.5 | 0.0% | 0.0% | 64.2% |
| Sheffield United | 26.6 | 0.0% | 0.0% | 87.3% |

The full table is in [`outputs/season_odds.csv`](outputs/season_odds.csv). Even the strongest side wins the title in fewer than half of the simulated seasons, which is the main point of the exercise: ratings shift the odds, they do not decide the outcome.

## The web app

| Page | What it does |
|---|---|
| Home | Start or continue the season |
| Teams | Clubs and their ratings |
| Fixtures and Results | Play one gameweek at a time and see the scores |
| Standings | Live table with Champions League, Europa and relegation zones |
| Season Odds | Run 100 to 5,000 simulated seasons for any seed and see the probabilities |
| Promoted | Who went down and who came up, then start the next season |

## How to run

```powershell
git clone https://github.com/Elijjjaaaahhhhh/EPL_Simulator.git
cd EPL_Simulator
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
flask run
```

Open `http://127.0.0.1:5000/`. From the terminal:

```powershell
python simulate.py --seed 7                 # one season, final table
python montecarlo.py --runs 2000 --seed 1   # odds table, CSV and chart in outputs/
pip install pytest; pytest -q               # tests
```

## What changed in the 2026 upgrade

The original 2024 version picked a winner from the ratings and then generated a scoreline to fit. It also could not reliably build a fixture list, could replay or skip weeks, and crashed when starting a second season. The upgrade:

- replaced the match logic with a Poisson goals model, so draws and upsets happen at realistic rates;
- rebuilt fixture generation with the circle method, guaranteeing a valid 38-week calendar;
- made weeks play once and in order, made promotion idempotent and fixed next-season rating updates;
- added the Monte Carlo odds engine, the Season Odds page, a command-line season, tests and CI.

## Project structure

```text
EPL_Simulator/
|-- models.py           # LCG, Poisson draws, fixtures, match model, table, promotion
|-- montecarlo.py       # many-season simulation, CSV and chart output
|-- app.py              # Flask routes, including /odds
|-- simulate.py         # one season from the command line
|-- data/teams.json     # club ratings
|-- templates/, static/ # web pages and styles
|-- tests/              # pytest suite
|-- outputs/            # season odds CSV
`-- .github/workflows/  # runs the tests on every push
```

## Limitations

- Ratings are set by hand. The natural next step is estimating attack and defence strengths from past results (a Dixon-Coles style model) and checking the odds against real final tables.
- A rating is fixed for the whole season: no form, injuries or transfers.
- Promoted clubs get random ratings within a band rather than ratings based on their Championship season.

## About the author

Built by **Chidera Elijah Ibeh**, a Business Intelligence Analyst in Lagos working across SQL, Python, Power BI and Microsoft Fabric.

| Certification | Earned | Credential |
|---|---|---|
| Microsoft Certified: Fabric Data Engineer Associate (DP-700) | December 2026 | [Verify](https://learn.microsoft.com/en-us/users/elijahibeh-1354/credentials/certification/fabric-data-engineer-associate?tab=credentials-tab) |
| Microsoft Certified: Fabric Analytics Engineer Associate (DP-600) | November 2026 | [Verify](https://learn.microsoft.com/en-us/users/elijahibeh-1354/credentials/certification/fabric-analytics-engineer-associate?tab=credentials-tab) |
| Microsoft Certified: Machine Learning Operations Engineer Associate (AI-300) | October 2026 | [Verify](https://learn.microsoft.com/en-us/users/elijahibeh-1354/credentials/certification/operationalizing-machine-learning-and-generative-ai-solutions?tab=credentials-tab) |

[Portfolio](https://chidera-portfolio-rose.vercel.app/) | [LinkedIn](https://www.linkedin.com/in/elijah-ibeh) | [GitHub](https://github.com/Elijjjaaaahhhhh)
