"""National indicators and Electoral College simulation from notebook section 7."""

from datetime import date
from math import sqrt

import numpy as np


POLL_HALF_LIFE_DAYS = 30


def estimate_signals(config, cutoff, new_observations=()):
    start_date = date.fromisoformat(config["prior_date"])
    election_day = date.fromisoformat(config["election_day"])
    if not start_date <= cutoff < election_day:
        raise ValueError(f"Presek mora biti med {start_date:%d. %m. %Y} in dnevom pred volitvami.")

    observations = {}
    after_cutoff = 0
    valid_signals = {settings["signal"] for settings in config["priors"]}
    for row in [*config["observations"], *new_observations]:
        signal, observation_id, observed, released, value, sd, source = row
        observed_on = date.fromisoformat(observed)
        released_on = date.fromisoformat(released)
        if signal not in valid_signals:
            raise ValueError(f"Neznan kazalnik: {signal}.")
        if not start_date <= observed_on <= released_on or sd <= 0 or not np.isfinite([value, sd]).all():
            raise ValueError("Preveri datume in vrednosti meritev. Objava ne more biti pred koncem merjenja.")
        if released_on > cutoff:
            after_cutoff += 1
            continue
        key = (signal, observation_id)
        measurement = (observed_on, released_on, value, sd, source)
        previous = observations.get(key)
        if previous is not None and released_on == previous[1] and measurement != previous:
            raise ValueError("Za isto meritev in datum objave sta vneseni dve različni vrednosti.")
        if previous is None or released_on > previous[1]:
            observations[key] = measurement

    estimates = {}
    used = []
    for settings in config["priors"]:
        signal = settings["signal"]
        measurements = sorted(
            (observed, released, key[1], value, sd, source)
            for key, (observed, released, value, sd, source) in observations.items()
            if key[0] == signal
        )
        annual_variance = settings["annual_change_sd"] ** 2
        if signal != "poll_margin":
            measurements = measurements[-1:]
        if measurements:
            ages = np.array([(cutoff - row[0]).days for row in measurements])
            # Center ages at the newest measurement so at least one weight is always one.
            weights = np.exp2(-(ages - ages[-1]) / POLL_HALF_LIFE_DAYS)
            weights /= weights.sum()
            mean = np.dot(weights, [row[3] for row in measurements])
            variance = np.sum((weights * [row[4] for row in measurements]) ** 2)
            # Each time interval affects all measurements taken before it.
            intervals = -np.diff(ages, append=0)
            variance += annual_variance * np.dot(intervals, weights.cumsum() ** 2) / 365.25
            used.extend(
                (signal, key, observed.isoformat(), released.isoformat(), value, sd, source, weight)
                for (observed, released, key, value, sd, source), weight in zip(measurements, weights)
            )
        else:
            mean = settings["prior_mean"]
            variance = settings["prior_sd"] ** 2
            variance += annual_variance * (cutoff - start_date).days / 365.25
        horizon_variance = variance + annual_variance * (election_day - cutoff).days / 365.25
        estimates[signal] = {
            "mean": mean, "current_sd": sqrt(variance), "election_sd": sqrt(horizon_variance),
            "measurements": len(measurements),
        }
    return estimates, used, after_cutoff


SIGNAL_BOUNDS = {
    "poll_margin": (-100, 100), "approval": (0, 100), "gdp": (-100, 100),
    "inflation": (-100, 100), "unemployment": (0, 100),
}


def _draw_inputs(config, estimates):
    count = config["simulation_count"]
    rng = np.random.default_rng(2028)
    draws = dict(zip(estimates, rng.normal(
        [estimate["mean"] for estimate in estimates.values()],
        [estimate["election_sd"] for estimate in estimates.values()],
        size=(count, len(estimates)),
    ).T))
    common = rng.standard_normal((count, 1))
    state = rng.standard_normal((count, len(config["states"])))
    return draws, common, state


def _signal_score(signal, values):
    if signal == "poll_margin":
        return values.clip(-100, 100)
    if signal == "approval":
        return np.clip(100 * (values.clip(0, 100) - 50) / 15, -100, 100)
    if signal == "gdp":
        return np.clip(50 * (values - 2), -100, 100)
    if signal == "inflation":
        return np.clip(50 * (2 - values), -100, 100)
    return np.clip(50 * (4 - values.clip(0, 100)), -100, 100)


def _national_draws(config, weights, scores):
    _, poll, economy, approval, incumbent = weights
    sign = {"D": 1, "R": -1}[config["incumbent_party"]]
    economic_score = sign * (scores["gdp"] + scores["inflation"] + scores["unemployment"]) / 3
    return (
        poll * scores["poll_margin"] + economy * economic_score
        + approval * sign * scores["approval"]
        + incumbent * 100 * sign * int(config["incumbent_running"])
    )


def forecast_electoral_college(config, estimates):
    states = config["states"]
    state_columns = {state["code"]: index for index, state in enumerate(states)}
    electors = np.array([state["electors"] for state in states])
    midterm_lean = np.array([state["midterm_lean"] for state in states])
    presidential_lean = np.array([state["presidential_lean"] for state in states])
    draws, common_shocks, state_shocks = _draw_inputs(config, estimates)
    scores = {signal: _signal_score(signal, values) for signal, values in draws.items()}
    output = {}
    for variant in config["models"]:
        weights = np.array(variant["weights"]) / 100
        midterm = weights[0]
        lean = midterm * midterm_lean + (1 - midterm) * presidential_lean
        national = _national_draws(config, weights, scores)
        margins = (
            np.clip(national[:, None] + lean, -100, 100)
            + common_shocks * variant["common_sd"] + state_shocks * variant["local_sd"]
        )
        state_wins = margins > 0
        dem_electors = state_wins @ electors
        for district in config["districts"]:
            margin = margins[:, state_columns[district["state"]]] + district["offset"]
            dem_electors += (margin > 0) * district["electors"]
        low, median, high = np.quantile(dem_electors, [0.1, 0.5, 0.9], method="inverted_cdf")
        output[variant["name"]] = {
            "dem_win": (dem_electors >= 270).mean(),
            "rep_win": (dem_electors <= 268).mean(),
            "tie": (dem_electors == 269).mean(),
            "electors": (int(low), int(median), int(high)),
            "states": dict(zip(state_columns, state_wins.mean(axis=0))),
        }
    return output


def _electoral_pivots(config, variant, common, state_shocks):
    """National margins at which each draw reaches 269 and 270 D electors."""
    states = config["states"]
    positions = {state["code"]: index for index, state in enumerate(states)}
    midterm_weight = variant["weights"][0] / 100
    lean = np.array([
        midterm_weight * state["midterm_lean"] + (1 - midterm_weight) * state["presidential_lean"]
        for state in states
    ])
    district_columns = [positions[unit["state"]] for unit in config["districts"]]
    shocks = common * variant["common_sd"] + state_shocks * variant["local_sd"]
    all_shocks = np.column_stack((
        shocks, shocks[:, district_columns] + [unit["offset"] for unit in config["districts"]],
    ))
    all_leans = np.concatenate((lean, lean[district_columns]))
    thresholds = np.where(all_shocks > 100, -np.inf, -all_shocks - all_leans)
    thresholds[all_shocks <= -100] = np.inf
    electoral_votes = np.array([unit["electors"] for unit in [*states, *config["districts"]]])
    ordered = np.argsort(thresholds, axis=1)
    cumulative = electoral_votes[ordered].cumsum(axis=1)
    rows = np.arange(len(ordered))
    return tuple(thresholds[rows, ordered[rows, (cumulative >= target).argmax(axis=1)]] for target in (269, 270))


def _majority_boundary(wins, lower, upper, increasing):
    """Return the boundary between the two tested sides of a monotone rule."""
    wins_at_lower = wins(lower)
    if wins_at_lower == wins(upper):
        return {"operator": "all" if wins_at_lower else "none", "threshold": None}
    for _ in range(19):
        midpoint = (lower + upper) / 2
        if wins(midpoint) == increasing:
            upper = midpoint
        else:
            lower = midpoint
    return {"operator": "above" if increasing else "below", "threshold": (lower + upper) / 2}


def describe_victory_boundary(condition, unit):
    operator = condition["operator"]
    if operator == "all":
        return "V celotnem razponu"
    if operator == "none":
        return "Nikjer v razponu"
    relation = "nad" if operator == "above" else "pod"
    threshold = f'{condition["threshold"]:.2f}'.replace(".", ",")
    return f"Približno {relation} {threshold} {unit}"


def victory_conditions(config, estimates):
    """Conditional 50% boundaries and one-point sensitivities for both M3 variants."""
    draws, common, state_shocks = _draw_inputs(config, estimates)
    scores = {signal: _signal_score(signal, values) for signal, values in draws.items()}
    sign = {"D": 1, "R": -1}[config["incumbent_party"]]
    result = {}

    for variant in config["models"]:
        weights = np.array(variant["weights"]) / 100
        _, poll, economy, approval, incumbent = weights
        scale = {
            "poll_margin": poll, "approval": sign * approval,
            "gdp": sign * economy / 3, "inflation": sign * economy / 3,
            "unemployment": sign * economy / 3,
        }
        national = _national_draws(config, weights, scores)
        pivot_r, pivot_d = _electoral_pivots(config, variant, common, state_shocks)

        def probabilities(values):
            return {"D": float((values > pivot_d).mean()), "R": float((values <= pivot_r).mean())}

        baseline = probabilities(national)

        def contribution(signal, target):
            change = target - estimates[signal]["mean"]
            return scale[signal] * (_signal_score(signal, draws[signal] + change) - scores[signal])

        def conditions(scenario, lower, upper, d_increases):
            return {
                party: _majority_boundary(
                    lambda value: probabilities(scenario(value))[party] > 0.5,
                    lower, upper, increasing,
                )
                for party, increasing in (("D", d_increases), ("R", not d_increases))
            }

        rows = {}
        for signal, (lower, upper) in SIGNAL_BOUNDS.items():
            mean = estimates[signal]["mean"]
            d_increases = scale[signal] * (-1 if signal in {"inflation", "unemployment"} else 1) > 0
            bounds = conditions(lambda value: national + contribution(signal, value), lower, upper, d_increases)
            step = min(1.0, upper - mean) if mean < upper else -1.0
            after = probabilities(national + contribution(signal, mean + step))
            rows[signal] = {
                **bounds, "mean": mean, "range": (lower, upper), "step": step,
                "change": {party: 100 * (after[party] - baseline[party]) for party in ("D", "R")},
            }

        gdp_mean = estimates["gdp"]["mean"]
        poll_range = SIGNAL_BOUNDS["poll_margin"]
        joint = []
        for gdp in (gdp_mean - 1, gdp_mean + 1):
            with_gdp = national + contribution("gdp", gdp)
            joint.append({
                "gdp": gdp,
                **conditions(lambda value: with_gdp + contribution("poll_margin", value), *poll_range, True),
            })

        incumbent_scenarios = {
            running: probabilities(national + incumbent * 100 * sign * (int(running) - int(config["incumbent_running"])))
            for running in (False, True)
        }
        result[variant["name"]] = {
            "baseline": baseline, "signals": rows, "poll_and_gdp": joint, "incumbent": incumbent_scenarios,
        }
    return result
