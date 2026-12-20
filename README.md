# Fantasy Football ML

A machine learning research project that predicts weekly **PPR fantasy points** for NFL quarterbacks, running backs, wide receivers and tight ends, and tests whether ML beats simple recent-form baselines.

**Team:** Partner A (data & features) · Partner B (modeling & evaluation)

# Deployed StreamLit

https://ff-ml-predictions.streamlit.app/

## Research questions

1. Can a machine learning model using usage, matchup and Vegas features predict weekly PPR points more accurately than a simple recent-form baseline?
2. Which features matter most, and does that differ by position?
3. Where does the model fail?
4. How does it compare with expert projections and Vegas-based baselines?

## Data

Free data from [nflverse](https://github.com/nflverse/nflverse-data/releases): weekly player stats, schedules (Vegas lines, rest days) and snap counts, 2020-2026.

- Train: 2020-2024 · Test: 2025 · Live predictions: 2026 season

## Results

**Headline (2025 test season, players with a real role):** our final model, a median linear regression trained separately for each position, cut the average prediction error from **5.55 to 4.98 PPR points per game (−10.3%)** compared with a last-3-games average, and improved every position: QB −8.7%, RB −9.4%, WR −10.8%, TE −12.0%. Across all players: 4.72 → 4.26 (−9.7%). The model was chosen on the 2024 season, so 2025 is an untouched test.

**Against outside projections (same 2025 games):** the model **ties Sleeper's weekly projections** (4.98 vs 5.00 points; a bootstrap finds no clear difference at any position) and beats a Vegas-adjusted baseline (last-3 average scaled by the team's implied total: 5.71). The model was frozen before this comparison. Table: [`reports/tables/market_baseline_2025.csv`](reports/tables/market_baseline_2025.csv).

![MAE by position](reports/figures/mae_by_position.png)

**What the model relies on:** usage (targets, snap %, carry share, WOPR) matters more than efficiency or touchdowns for RB, WR and TE; for QBs the importance results are unreliable: the top features (receptions, targets) are an artifact of rare catches of tipped passes (see `docs/DECISIONS.md`, Dec 2).

![Top features by position](reports/figures/feature_importance_top10.png)

**Where it fails:** touchdown spikes (2+ TD games are 10% of games but about 20% of the error) and sudden role changes; early-season weeks are not harder.

Full tables: [`reports/tables/`](reports/tables/). Live 2026 predictions: [`predictions/2026/`](predictions/2026/).

## Project docs

- [Research summary](docs/RESEARCH_SUMMARY.md): the whole project in one file
- [Research log](docs/RESEARCH_LOG.md)
- [Decisions](docs/DECISIONS.md)
- [Poster evidence tracker](docs/POSTER_EVIDENCE.md)

## How to run

Notebooks run locally in **VS Code** (Jupyter notebooks), Python 3.10+.

1. Install [VS Code](https://code.visualstudio.com/) with the **Python** and **Jupyter** extensions
2. From the repo folder, create a virtual environment and install the packages:
   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. **Weekly predictions in one command** (run from the repo folder on Tuesday or Wednesday, after Monday Night Football):
   ```bash
   python -m src.pipeline.weekly_update
   ```
   It downloads the newest data, cleans it, builds the features, trains the final model on every played game, and saves `predictions/2026/week_XX.csv` for the next unplayed week (players ruled Out are skipped). An existing week's file is never overwritten. Add `--skip-download` to reuse the data already in `data/raw/`.
4. **Notebooks** (the full analysis): open one in VS Code, pick the `.venv` kernel (top right), and run them in order: `01_load_data` → `02_clean_data` → `04_features` → `05_baselines_models`. `03_exploration` is optional; `06_feature_importance`, `07_error_analysis`, `08_live_scoring` (scores finished weeks), `09_poster_figures` and `10_market_baseline` (downloads Sleeper's 2025 projections; run it before the last cells of `07_error_analysis`) are analysis. Data files are rebuilt locally and are not in Git
