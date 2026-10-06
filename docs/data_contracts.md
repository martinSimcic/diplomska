# Data interfaces

## Historical data

`python -m src.collect` downloads source CSV, XLSX and PDF files into `data/raw` and writes URL, byte count, download time and SHA-256 to `manifest.json`. Downloads are explicit, not performed by the dashboard. Existing research notes are retained.

`python -m src.data` exports `data/processed/candidates.csv` and `returns.csv`. Each return identifies office, year, state, district, unit, D/R/other votes, two-party share, margin and contested status. `0` in a non-reported uncontested race means missing reported vote counts, not a measured zero turnout. Such races are excluded from training. Historical state and district labels are not proof of unchanged boundaries.

Sources: MIT/MEDSL constituency returns through 2016/2018; FEC spreadsheets for 2020 and 2022; House Clerk 2024 congressional returns; MEDSL 2024 presidential returns. ME/NE 2024 presidential district counts are transcribed from the certified Maine certificate and Nebraska canvass, with source URLs in `presidential_districts_2024.csv`. The optional Maine XLSX download currently returns HTTP 403; it is not used by the pipeline.

## Forecast runs

`python -m src.research --draws 10000 --as-of 2026-10-06`

Exports office-specific JSON summaries, input CSVs, compressed predictive draws, backtest scores and predictions into `outputs`. The default status is `historical_baseline_projection`; the cutoff label does not mean 2026 polls were collected. Seeds and model hyperparameters are recorded or fixed in source. Files are reproducible given identical data and dependencies; timestamps can differ.

## Optional polling CSV

Required columns: `poll_id,office,election_year,unit,pollster,field_end,published_at,sample_size,dem_share,rep_share,source_url`.

- Office is `house`, `senate` or `president`; units must exactly match an exported input file.
- Shares are fractions of all respondents, not percentages; D+R must be at most 1. The effective D/R sample size is approximated by n(D+R).
- Dates are UTC publication and fieldwork end dates, both no later than the cutoff. Provide one row per independent poll estimate, not each repeated publication. A syndicated poll must share one poll ID.
- `source_url` must identify the original questionnaire or release. Generic-ballot and national polls cannot be inserted as local candidate polls.
- One roster/matchup per office/run is assumed. The current interface does not mix candidate matchups or estimate candidate identity effects; keep different hypothetical matchups in separate runs and report their identities outside the CSV.
- Run with `--polls path/to/polls.csv --as-of YYYY-MM-DD`. The resulting status is `uncalibrated_poll_updated_projection`. This update is exploratory until the research protocol's historical polling validation is completed.

## Dashboard

`python -m src.server --port 8765` serves only on `127.0.0.1`.

- `GET /api/meta`: model status, allocations, assumptions and baseline summaries.
- `GET /api/forecast?office=president&swing=2&conditions={...}`: additive D−R margin shift, then conditional filtering of joint draws; unit → `D`/`R` conditions. Events with fewer than 500 draws return unavailable rather than a confident probability.
- `POST /api/turnout`: JSON object with `cells`; each cell has `name,population,turnout,dem_support` and optional `two_party_fraction` (default 1). All probabilities in [0,1], population nonnegative. Cells must form disjoint population groups; that substantive assumption cannot be checked from numeric input alone.

The turnout API returns vote-share accounting and one-group-at-a-time tie thresholds, holding every other input fixed. Crossing the support threshold favors D; crossing a turnout threshold favors the group’s preferred party. Thresholds outside [0,1] are infeasible. These are population scenarios, not turnout interventions with identified causal effects. Dashboard names only change labels.

Minimal electoral paths are inclusion-minimal combinations within at most 12 competitive units, with other results fixed at marginal favorites. Frequencies concern the complete displayed joint scenario; they are not products of independent race probabilities, exhaustive path probabilities, or probabilities of arbitrary overlapping coalitions.
