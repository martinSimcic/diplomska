"""Scenariji za isti model elektorskega kolegija kot v notebooku."""

import json
from pathlib import Path
from statistics import NormalDist

import numpy as np


# Referenčna vrednost, razdalja do polnega signala, predznak, delilec uteži.
FACTORS = {
    "approval": (50, 15, 1, 3),
    "gdp": (2, 2, 1, 9),
    "inflation": (2, 2, -1, 9),
    "unemployment": (4, 2, -1, 9),
}
MIN_POLL_SD = 2.0
NORMAL = NormalDist()


class Forecast:
    """Izhodišče M2 in ponovljivi skupni žrebi za primerjavo scenarijev."""

    def __init__(self, inputs):
        self.inputs = inputs
        self.states = list(inputs["centers"])
        self.center = np.array([inputs["centers"][state] for state in self.states])
        self.state_shift = np.array([state != "DC" for state in self.states])
        self.sigma = inputs["sigma"]
        self.rho = inputs["rho"]
        self.factors = inputs["factors"]
        self.index_effect = inputs["index_effect"]
        self.sign = inputs["incumbent_sign"]
        turnout = np.array([inputs["national_weights"][state] for state in self.states])
        self.national_weights = turnout / turnout.sum()

        self.unit_state = np.array([
            *range(len(self.states)),
            *(self.states.index(district[:2]) for district in inputs["district_offsets"]),
        ])
        self.unit_offset = np.array([
            *np.zeros(len(self.states)), *inputs["district_offsets"].values(),
        ])
        self.unit_votes = np.array([
            *(inputs["statewide_votes"][state] for state in self.states),
            *np.ones(len(inputs["district_offsets"]), dtype=int),
        ])
        if self.unit_votes.sum() != 538:
            raise ValueError("Model mora vsebovati 538 elektorskih glasov.")
        rng = np.random.default_rng(inputs["seed"])
        draws = inputs["draws"]
        common = rng.standard_normal((draws, 1))
        local = rng.standard_normal((draws, len(self.states)))
        self.deviations = self.sigma * (np.sqrt(self.rho) * common + np.sqrt(1 - self.rho) * local)
        self.measurement_noise = rng.standard_normal(draws)

    @classmethod
    def load(cls, path):
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    def _factor_score(self, name, value):
        neutral, full_range, direction, _ = FACTORS[name]
        return self.sign * np.clip(direction * (value - neutral) / full_range, -1, 1)

    def factor_shift(self, factors):
        """Sprememba demokratskega deleža v odstotnih točkah glede na M2."""
        return sum(
            self.index_effect * (self._factor_score(name, value) - self._factor_score(name, self.factors[name]))
            / FACTORS[name][3]
            for name, value in factors.items()
        )

    def factor_value_at_shift(self, name, target_shift):
        neutral, full_range, direction, divisor = FACTORS[name]
        score = self._factor_score(name, self.factors[name]) + divisor * target_shift / self.index_effect
        if abs(score) > 1:
            return None
        value = neutral + full_range * score / (direction * self.sign)
        if value < 0 and name in {"approval", "unemployment"}:
            return None
        return float(value)

    def _prior(self, factors):
        center = self.center + self.factor_shift(factors) * self.state_shift
        return center, center + self.deviations

    def _poll_basis(self, factors, area, sample_size):
        if sample_size <= 0:
            raise ValueError("Velikost vzorca mora biti pozitivna.")
        center, draws = self._prior(factors)
        if area == "US":
            weights = self.national_weights
            expected, observed = float(center @ weights), draws @ weights
        else:
            index = self.states.index(area)
            weights = np.zeros(len(self.states))
            weights[index] = 1
            expected, observed = center[index], draws[:, index]

        # Cov(X, w'X) in Var(w'X + napaka meritve), v odstotnih točkah.
        covariance = self.sigma**2 * (self.rho + (1 - self.rho) * weights)
        poll_sd = np.sqrt(2500 / sample_size + MIN_POLL_SD**2)
        observation_var = float(weights @ covariance + poll_sd**2)
        gain = covariance / observation_var
        simulated_poll = observed + poll_sd * self.measurement_noise
        return center, draws, expected, simulated_poll, gain, covariance

    def _votes(self, draws):
        return (draws[:, self.unit_state] + self.unit_offset > 50) @ self.unit_votes

    def run(self, factors=None, poll=None):
        """Vrne elektorsko porazdelitev in analitične verjetnosti po državah."""
        factors = {} if factors is None else factors
        if poll is None:
            center, draws = self._prior(factors)
            sd = np.full(len(self.states), self.sigma)
        else:
            area, sample_size, dem_share = poll
            if not 0 <= dem_share <= 100:
                raise ValueError("Delež ankete mora biti med 0 in 100.")
            center, draws, expected, simulated, gain, covariance = self._poll_basis(factors, area, sample_size)
            center = center + gain * (dem_share - expected)
            draws = draws + (dem_share - simulated)[:, None] * gain
            sd = np.sqrt(self.sigma**2 - gain * covariance)

        electoral_votes = self._votes(draws)
        low, median, high = np.quantile(electoral_votes, [0.1, 0.5, 0.9], method="inverted_cdf")
        radius = NORMAL.inv_cdf(0.90) * sd
        dem_prob = np.array([NORMAL.cdf(z) for z in (center - 50) / sd])
        return {
            "dem_win": float(np.mean(electoral_votes >= 270)),
            "rep_win": float(np.mean(electoral_votes <= 268)),
            "tie": float(np.mean(electoral_votes == 269)),
            "dem_ev": [int(low), int(median), int(high)],
            "histogram": np.bincount(electoral_votes, minlength=539),
            "states": dict(zip(self.states, zip(
                np.clip(center, 0, 100), dem_prob,
                np.clip(center - radius, 0, 100), np.clip(center + radius, 0, 100),
            ))),
        }

    def _thresholds(self, intercept, slope):
        # Za vsak žreb najdemo vrednost, pri kateri se obrne 269. oziroma
        # 270. elektorski glas. Pri nespremenljivi enoti je meja neskončna.
        margins = 50 - intercept[:, self.unit_state] - self.unit_offset
        unit_slope = slope[self.unit_state]
        crossing = np.where(margins < 0, -np.inf, np.inf)
        np.divide(margins, unit_slope, out=crossing, where=unit_slope > 0)
        order = np.argsort(crossing, axis=1)
        votes = np.cumsum(self.unit_votes[order], axis=1)
        threshold = []
        for required in (269, 270):
            column = (votes >= required).argmax(axis=1)
            pivot = crossing[np.arange(len(crossing)), order[np.arange(len(crossing)), column]]
            threshold.append(float(np.median(pivot)))
        return tuple(threshold)

    def shift_thresholds(self):
        """Meji za več kot 50 % žrebov za R (pod) in D (nad)."""
        return self._thresholds(self.center + self.deviations, self.state_shift)

    def poll_thresholds(self, area="US", sample_size=1000, factors=None):
        _, draws, _, simulated, gain, _ = self._poll_basis(
            {} if factors is None else factors, area, sample_size
        )
        return self._thresholds(draws - simulated[:, None] * gain, gain)
