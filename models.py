"""Season simulation engine.

The engine is deliberately dependency-free: randomness comes from a seeded
linear congruential generator so every season can be replayed exactly, and
goals are drawn from Poisson distributions whose means depend on the gap in
team ratings plus home advantage.
"""

import math


class LCMRandom:
    """Linear congruential generator (Numerical Recipes constants)."""

    def __init__(self, seed=1):
        self.a = 1664525
        self.c = 1013904223
        self.m = 2**32
        self.seed = seed % self.m

    def random(self):
        self.seed = (self.a * self.seed + self.c) % self.m
        return self.seed / self.m

    def randint(self, low, high):
        return low + int(self.random() * (high - low + 1))

    def uniform(self, low, high):
        return low + (high - low) * self.random()

    def shuffle(self, lst):
        """Fisher-Yates shuffle in place."""
        for i in range(len(lst) - 1, 0, -1):
            j = self.randint(0, i)
            lst[i], lst[j] = lst[j], lst[i]

    def sample(self, lst, k):
        """k distinct items, without replacement."""
        pool = list(lst)
        self.shuffle(pool)
        return pool[:k]

    def poisson(self, lam):
        """Knuth's method; fine for the small means used for goals."""
        limit = math.exp(-lam)
        k, p = 0, 1.0
        while True:
            p *= self.random()
            if p <= limit:
                return k
            k += 1


class Team:
    def __init__(self, name, rating):
        self.name = name
        self.rating = rating
        self.reset()

    # Kept for templates and scripts written against the original version.
    @property
    def win_prob(self):
        return self.rating

    def reset(self):
        self.wins = 0
        self.draws = 0
        self.losses = 0
        self.goals_scored = 0
        self.goals_against = 0

    def update_stats(self, scored, against):
        self.goals_scored += scored
        self.goals_against += against
        if scored > against:
            self.wins += 1
        elif scored < against:
            self.losses += 1
        else:
            self.draws += 1

    def played(self):
        return self.wins + self.draws + self.losses

    def points(self):
        return self.wins * 3 + self.draws

    def goal_difference(self):
        return self.goals_scored - self.goals_against


class League:
    NON_EPL_TEAMS = [
        "Norwich", "Watford", "Huddersfield", "Derby", "Bristol City", "Cardiff",
        "Middlesbrough", "Swansea", "Reading", "QPR", "Blackburn", "Millwall",
        "Stoke", "Preston", "Birmingham", "Hull", "Coventry", "Sheffield Wed",
    ]

    WEEKS = 38
    BASE_GOALS = 1.35       # league-average goals per team per match
    HOME_ADVANTAGE = 1.25   # ratio of home to away expected goals for equal teams
    SENSITIVITY = 3.0       # how strongly the rating gap moves expected goals
    PROMOTED_RATING = (0.25, 0.40)
    REGRESSION = 0.2        # share of the gap to the mean closed between seasons

    def __init__(self, teams, seed=1):
        self.teams = [Team(name, rating) for name, rating in teams.items()]
        self.random = LCMRandom(seed)
        self.fixtures = []
        self.results = []
        self.history = []
        self.current_week = 0
        self.season = 1
        self.promoted = None
        self.relegated = None

    # ----- fixtures -------------------------------------------------------
    def generate_fixtures(self):
        """Double round robin with the circle method.

        Every team plays once per week, each pair meets home and away, and
        each team gets 19 home games. The order of teams is shuffled so each
        seed gives a different calendar.
        """
        teams = self.teams[:]
        self.random.shuffle(teams)
        n = len(teams)
        if n % 2:
            raise ValueError("League needs an even number of teams")
        rounds = []
        rotation = teams[:]
        for rnd in range(n - 1):
            pairs = []
            for i in range(n // 2):
                a, b = rotation[i], rotation[n - 1 - i]
                # alternate venues so nobody gets long home or away runs
                if (rnd + i) % 2 == 0:
                    pairs.append((a, b))
                else:
                    pairs.append((b, a))
            rounds.append(pairs)
            rotation = [rotation[0]] + [rotation[-1]] + rotation[1:-1]
        second_half = [[(away, home) for home, away in pairs] for pairs in rounds]
        self.fixtures = rounds + second_half

    def get_fixtures(self, week):
        if 0 <= week < len(self.fixtures):
            return self.fixtures[week]
        return []

    # ----- match model ----------------------------------------------------
    def expected_goals(self, home, away):
        gap = home.rating - away.rating
        home_xg = self.BASE_GOALS * math.sqrt(self.HOME_ADVANTAGE) * math.exp(self.SENSITIVITY * gap / 2)
        away_xg = self.BASE_GOALS / math.sqrt(self.HOME_ADVANTAGE) * math.exp(-self.SENSITIVITY * gap / 2)
        return home_xg, away_xg

    def simulate_match(self, home, away):
        home_xg, away_xg = self.expected_goals(home, away)
        return self.random.poisson(home_xg), self.random.poisson(away_xg)

    def simulate_week(self, week):
        if week != self.current_week:
            return  # weeks are played in order, and only once
        week_results = []
        for home, away in self.get_fixtures(week):
            home_score, away_score = self.simulate_match(home, away)
            home.update_stats(home_score, away_score)
            away.update_stats(away_score, home_score)
            week_results.append((home.name, away.name, home_score, away_score))
        self.results.append(week_results)
        self.current_week += 1

    def simulate_season(self):
        while self.current_week < self.WEEKS:
            self.simulate_week(self.current_week)
        return self.get_standings()

    def get_results(self, week):
        if 0 <= week < len(self.results):
            return self.results[week]
        return []

    # ----- table and season turnover --------------------------------------
    def get_standings(self):
        if all(team.played() == 0 for team in self.teams):
            return sorted(self.teams, key=lambda t: t.name)
        return sorted(
            self.teams,
            key=lambda t: (t.points(), t.goal_difference(), t.goals_scored),
            reverse=True,
        )

    def get_promoted_teams(self):
        """Relegate the bottom three and promote three Championship clubs.

        Idempotent within a season, so refreshing the page does not keep
        swapping clubs.
        """
        if self.promoted is not None:
            return self.promoted
        current = {t.name for t in self.teams}
        relegated = self.get_standings()[-3:]
        candidates = [name for name in self.NON_EPL_TEAMS if name not in current]
        promoted = self.random.sample(candidates, 3)
        for team in relegated:
            self.teams.remove(team)
        for name in promoted:
            self.teams.append(Team(name, round(self.random.uniform(*self.PROMOTED_RATING), 3)))
        self.relegated = [t.name for t in relegated]
        self.promoted = promoted
        return promoted

    def next_season(self):
        self.history.append({
            "season": self.season,
            "standings": [(t.name, t.points()) for t in self.get_standings()],
            "results": self.results,
        })
        self.get_promoted_teams()
        # ratings drift back toward the league mean, with a little noise
        mean = sum(t.rating for t in self.teams) / len(self.teams)
        for team in self.teams:
            drift = self.REGRESSION * (mean - team.rating)
            noise = self.random.uniform(-0.03, 0.03)
            team.rating = round(min(0.95, max(0.05, team.rating + drift + noise)), 3)
            team.reset()
        self.results = []
        self.current_week = 0
        self.season += 1
        self.promoted = None
        self.relegated = None
        self.generate_fixtures()
