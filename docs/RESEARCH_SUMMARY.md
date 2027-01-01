# Research Summary: Predicting Weekly Fantasy Football Points

Preston Laryea and Faraz Ayub · Big Data Analytics Association (BDAA), Ohio State · Machine Learning track · Fall 2026

## Abstract

We asked whether a simple, open machine learning model built only from free NFL data can predict weekly PPR fantasy points better than a recent-form baseline, and how close it gets to expert projections. We trained a median linear regression for each position (QB, RB, WR, TE) on 26 features that use only games played before kickoff, chose it on the 2024 season, froze it, and scored the 2025 season once. On 2025 players with a real role, it cut the average miss from **5.55 to 4.98 PPR points per game (−10.3%)** compared with a last-3-games average, improved every position, and **matched Sleeper's weekly projections** (4.98 vs 5.00; a bootstrap finds no clear difference at any position). Predictions for the 2026 season were committed to GitHub before kickoff each week; the five weeks scored so far (weeks 12–16) all beat the baseline, by 7.5%, 14.0%, 6.1%, 5.2% and 11.1%. The model's main weaknesses are touchdown spikes and backups who suddenly start.

## 1. Research questions and hypotheses

Written on Oct 15, 2026, before any model was trained.

**Research questions**

1. Can an ML model using usage, matchup and Vegas features predict weekly PPR points more accurately than a recent-form baseline?
2. Which features matter most, and does that differ by position?
3. Where does the model fail?
4. How does it compare with expert projections and Vegas-based baselines?

**Hypotheses and verdicts**

| | Hypothesis | Verdict | Evidence |
|---|---|---|---|
| H1 | A model with usage, matchup and Vegas features beats the last-3 average at every position on 2025 | Supported | QB −8.7%, RB −9.4%, WR −10.8%, TE −12.0% |
| H2 | Usage (targets, snaps, carries, air yards) matters more than touchdowns or efficiency | Supported for RB, WR, TE | Usage group importance TE 0.97, WR 0.83, RB 0.42; efficiency ≈ 0 |
| H3 | WR/TE: target share and air yards; RB: carries, snap %, implied total; QB: implied total and EPA per attempt | Mostly supported; QB inconclusive | WR: WOPR; TE: targets; RB: carry share, carries, snap % (not implied total); QB results are an artifact (section 6) |
| H4 | Largest errors in weeks 1–3, multi-TD games, and when a same-position teammate is injured | Partly supported | TD games: yes. Role changes: yes. Early weeks: no. Injury features: no gain |

H1 originally named gradient boosting as the model. Gradient boosting also beat the baseline (5.20 vs 5.55), but a median linear regression did better on the 2024 check and became the final model.

## 2. Data

Free [nflverse](https://github.com/nflverse/nflverse-data) data loaded with `nflreadpy`: **38,949 player-games from 1,347 QBs, RBs, WRs and TEs, 2020–2026**. One row = one player in one regular-season game. Full column definitions: [`data/DATA_DICTIONARY.md`](../data/DATA_DICTIONARY.md).

| Source | Loader | Used for |
|---|---|---|
| Weekly player stats | `load_player_stats(summary_level="week")` | The target (PPR points) and every box-score stat |
| Schedules | `load_schedules` | Vegas spread and total, home team, rest days |
| Snap counts | `load_snap_counts` | Snap share (`offense_pct`) |
| Player IDs | `load_players` | Mapping Pro Football Reference IDs (snap counts) to NFL GSIS IDs (stats) |
| Injury reports | `load_injuries` | The live "ruled Out" filter and the injury features we tested |

**Cleaning:** QB/RB/WR/TE only; regular season only; rows with a blank player ID dropped. Snap counts are joined through the ID table; 38 player-games (0.1%) have no snap match and stay blank.

| Season | Role | Player-games | Players | Used for modeling |
|---|---|---|---|---|
| 2020 | train | 5,543 | 602 | 4,941 |
| 2021 | train | 5,866 | 633 | 5,233 |
| 2022 | train | 5,808 | 608 | 5,200 |
| 2023 | train | 5,810 | 578 | 5,232 |
| 2024 | train (and 2024 check) | 5,876 | 590 | 5,286 |
| 2025 | test | 6,041 | 611 | 5,430 |
| 2026 | live (through week 12 when frozen) | 4,005 | 589 | 3,416 |
| **Total** | | **38,949** | **1,347** | **34,738** |

"Used for modeling" excludes each player's first game of a season, which has no history to build features from.

## 3. Features

The final model uses **26 features (feature set v2)**, every one known before kickoff.

**No leakage.** Rolling stats are built with `shift(1)`, so a game's "last 3" average never includes that game. Same-game stats are never features. Vegas lines, home/away and rest days are published before kickoff. "Last 3" means the player's previous 3 games this season; ratios are sum ÷ sum.

| Group | Features |
|---|---|
| History (3) | PPR points last game, last-3 average, season average |
| Usage (4) | Targets, receptions, carries, snap share (last 3) |
| Role (4) | Target share, air-yards share, WOPR, carry share (last 3) |
| Passing (6) | Attempts, passing yards, passing TDs, interceptions, EPA per attempt (blank under 20 attempts), rushing yards (last 3) |
| Efficiency (3) | Catch rate, yards per catch, yards per carry (last 3) |
| Team and opponent (2) | Team pass attempts per game; PPR points the defense allowed to the position |
| Game context (4) | Implied team total, game total, home/away, rest days |

**Rows we score.** Each player's first game of a season is dropped and tagged with `history_flag` (season opener, returning player, or new player). The headline uses **real-role players**: snap share ≥ 25% over the last 3 games. About a quarter of RB/WR/TE games are backups scoring about 1 point, which are easy to predict and flatter every model. The filter uses past snaps, so it is known before kickoff.

**Tested and not kept:** four injury features (same-position teammates ruled Out, the target and carry share they vacate, starting QB Out). See section 5.

## 4. Evaluation design

| Stage | Train on | Score on | Purpose |
|---|---|---|---|
| Choose (the "2024 check") | 2020–2023 | 2024 | Every choice: features, injury features, model type |
| Test | 2020–2024 | 2025, **once** | The reported result, from a frozen model |
| Live | Every played game, 2020 to now | Next 2026 week | A real-world test, committed before kickoff |

A random train/test split was rejected because it trains on games played after the ones it's tested on.

**Metric:** mean absolute error (MAE), the average miss in points. **Bias** = average prediction minus actual. One scoring function is used for every model and baseline, on the same rows.

| Baseline | Prediction |
|---|---|
| Last game | Points in the previous game |
| **Last-3 average (main baseline)** | Average points over the last 3 games |
| Sleeper | Sleeper's weekly PPR projection (free public API) |
| Vegas-tilted last-3 | Last-3 average × (implied team total ÷ 22.6, the 2020–24 league average) |

## 5. Model

```python
make_pipeline(
    SimpleImputer(strategy="median", add_indicator=True),          # fill blanks + "was missing" flags
    QuantileRegressor(quantile=0.5, alpha=0, solver="highs"),       # median linear regression
)
```

One model per position. The imputer fills blanks with the training median and adds a 0/1 "was missing" column. The quantile regression fits a weighted sum of the features, choosing weights that minimize absolute error, which targets the **median** instead of the mean.

**Why the median.** Weekly points are right-skewed: among 2020–24 real-role games the median is 7.9 points and the mean 9.8, and 58% of games fall below the mean. Rare touchdown games pull a mean model's predictions up for everyone, and MAE rewards predicting the median.

**Model choice on the 2024 check** (real-role MAE; [`model_choice_2024.csv`](../reports/tables/model_choice_2024.csv)):

| Model | QB | RB | WR | TE | All |
|---|---|---|---|---|---|
| Linear regression (mean) | **6.27** | 5.45 | 5.22 | 3.86 | 5.08 |
| Gradient boosting (absolute-error loss) | 6.38 | 5.32 | 5.17 | 3.86 | 5.05 |
| **Median linear regression (chosen)** | 6.30 | **5.31** | **5.12** | **3.79** | **5.00** |

**Feature tests on the 2024 check** (mean linear regression, overall MAE; [`v3_ablation_2024.csv`](../reports/tables/v3_ablation_2024.csv)). Rule: keep a change only if it lowers overall MAE; a tie goes to the simpler set.

| Feature set | Features | 2024 MAE |
|---|---|---|
| **v2 (kept)** | 26 | **5.080** |
| v2 + starting QB out | 27 | 5.080 |
| v2 − efficiency | 22 | 5.090 |
| v2 + injury features | 29 | 5.093 |

The injury features helped WRs slightly (5.217 → 5.198) but hurt TEs (3.855 → 3.942). The model was **frozen on Nov 29, 2026**.

## 6. Results on the 2025 test season

**Every model, real-role players** (MAE; [`model_comparison_wide.csv`](../reports/tables/model_comparison_wide.csv)):

| Model | QB | RB | WR | TE | All | vs last-3 |
|---|---|---|---|---|---|---|
| Last game | 8.52 | 7.42 | 6.33 | 5.14 | 6.55 | worse |
| Last-3 average | 7.38 | 6.26 | 5.39 | 4.26 | 5.55 | — |
| Gradient boosting | 6.87 | 5.87 | 5.01 | 4.05 | 5.20 | −6.3% |
| Linear regression (mean) | 6.65 | 5.77 | 5.01 | 3.91 | 5.11 | −7.9% |
| **Median linear regression (final)** | 6.74 | 5.67 | 4.81 | 3.75 | **4.98** | **−10.3%** |

All players, including backups: 4.26 vs 4.72 (−9.7%).

**Against Sleeper and Vegas**, on the 4,013 games (98%) that Sleeper also projected ([`market_baseline_2025.csv`](../reports/tables/market_baseline_2025.csv)):

| Position | Games | Model | Sleeper | Last-3 | Vegas × last-3 |
|---|---|---|---|---|---|
| QB | 492 | 6.52 | 6.83 | 7.27 | 7.62 |
| RB | 842 | 5.73 | 5.64 | 6.34 | 6.45 |
| WR | 1,713 | 4.84 | 4.81 | 5.43 | 5.58 |
| TE | 966 | 3.79 | 3.86 | 4.31 | 4.33 |
| **All** | **4,013** | **4.98** | **5.00** | 5.57 | 5.71 |

The last-3 baseline is 5.57 here and 5.55 in the headline because this table drops the 2% of games Sleeper didn't project.

**Bootstrap** (Sleeper's miss minus the model's miss, + = model better; 2,000 resamples of the games; [`market_baseline_bootstrap_2025.csv`](../reports/tables/market_baseline_bootstrap_2025.csv)):

| Position | Average gap (pts) | 95% range | Verdict |
|---|---|---|---|
| QB | +0.317 | −0.036 to +0.672 | Tie |
| RB | −0.090 | −0.273 to +0.091 | Tie |
| WR | −0.032 | −0.143 to +0.071 | Tie |
| TE | +0.072 | −0.039 to +0.181 | Tie |
| All | +0.024 | −0.053 to +0.101 | Tie |

Every range includes 0: the model **matches** Sleeper rather than beating it. Scaling recent form by the Vegas implied total made the baseline worse (5.71), because last-3 points already reflect the offense's strength.

## 7. Feature importance

Permutation importance on the 2024 check: shuffle one feature (or one group), measure how much MAE rises, repeat 10 times ([`feature_importance.csv`](../reports/tables/feature_importance.csv), [`group_importance.csv`](../reports/tables/group_importance.csv)).

| Group | QB | RB | WR | TE |
|---|---|---|---|---|
| Usage | 0.35 | 0.42 | **0.83** | **0.97** |
| History | 0.16 | **0.56** | 0.47 | 0.14 |
| Production | 0.09 | 0.35 | −0.01 | −0.00 |
| Efficiency | 0.17 | −0.01 | 0.01 | 0.00 |
| Matchup / context | 0.12 | 0.01 | 0.00 | 0.02 |

Top features: **RB** season average, carry share, rushing yards; **WR** season average, WOPR, snap share; **TE** targets, season average, snap share. A player's role is steadier week to week than his touchdowns or efficiency.

**The QB artifact.** QBs occasionally catch their own tipped passes. Only 3.2% of QB training rows have any reception in the last 3 games, and the model put large, opposite-sign weights on those rare values (WOPR +142.8, receptions +32.0, targets −22.5). On normal rows they cancel; shuffling one breaks the canceling and inflates MAE, so receiving features look important for QBs without being a real signal. We kept the frozen model and labeled the QB results as unreliable.

## 8. Error analysis

All 2025, real-role, final model. "Model gain" = how much lower the model's MAE is than the last-3 average.

| Touchdowns | Games | Model MAE | Last-3 MAE | Model gain | Bias |
|---|---|---|---|---|---|
| 0 TD | 2,841 (69%) | 3.58 | 4.57 | +21.6% | +1.58 |
| 1 TD | 833 | 7.02 | 6.64 | −5.7% | −5.48 |
| 2 TD | 278 | 9.46 | 9.18 | −3.0% | −8.73 |
| 3+ TD | 141 | 12.17 | 11.74 | −3.7% | −12.17 |

| Role change (this game's snap share vs last 3) | Games | Model MAE | Last-3 MAE | Model gain |
|---|---|---|---|---|
| Role shrank (−0.25 or more) | 311 | 5.44 | 6.30 | +13.7% |
| Stable | 3,554 | 4.87 | 5.46 | +10.8% |
| Role grew (+0.25 or more) | 228 | 5.99 | 5.95 | −0.6% |

| Games of history this season | Games | Model MAE | Model gain |
|---|---|---|---|
| 1 | 336 | 4.79 | +17.1% |
| 2 | 345 | 4.53 | +11.5% |
| 3 | 345 | 4.69 | +6.6% |
| 4+ | 3,067 | 5.08 | +9.8% |

- **Touchdowns:** the median model is far better in no-TD games and slightly worse in TD games. All 15 of the biggest 2025 misses were touchdown games, led by Jahmyr Gibbs, week 12 (predicted 15.1, scored 55.4).
- **Role changes:** a backup who suddenly starts is the only group where the baseline wins, e.g. Malik Willis, week 17 (predicted 3.9, scored 31.5; snap share 29% → 83%).
- **Early weeks are not harder:** the model's edge is largest after one game.
- **Backups:** the median model fixed most of the earlier mean model's backup problem.
- **Most accurate high scores:** all 10 most accurate 20+ point predictions were QBs, e.g. Patrick Mahomes, week 8 (predicted 22.0, scored 23.0; last-3 baseline 28.2).

## 9. Live 2026 testing

Each week, `python -m src.pipeline.weekly_update` downloads new data, rebuilds the features, retrains the frozen model on every played game, skips players ruled Out, and saves `predictions/2026/week_XX.csv`, refusing to overwrite an existing week. The file is committed before Thursday's kickoff, so the commit time proves the predictions came first. Notebook 08 scores each finished week ([`live_season_record.csv`](../reports/tables/live_season_record.csv)).

| Week | Model | Real-role games | Model MAE | Last-3 MAE | Model gain |
|---|---|---|---|---|---|
| 12 | Mean linear regression (before the freeze) | 260 | 5.13 | 5.54 | +7.5% |
| 13 | Median linear regression (frozen) | 220 | 4.77 | 5.55 | +14.0% |
| 14 | Median linear regression (frozen) | 237 | 4.97 | 5.30 | +6.1% |
| 15 | Median linear regression (frozen) | 266 | 5.00 | 5.27 | +5.2% |
| 16 | Median linear regression (frozen) | 252 | 4.50 | 5.06 | +11.1% |
| 17 | Median linear regression (frozen) | predicted, not yet scored (committed after the Thursday BAL–CIN kickoff) | | | |

Week 14 by position (real-role): QB 7.91 vs 8.90 (+11.2%), RB 4.76 vs 5.28 (+9.8%), WR 5.17 vs 5.17 (tie), TE 3.30 vs 3.67 (+10.1%). All players: 4.37 vs 4.71 (+7.1%).

Week 15 by position (real-role): QB 7.00 vs 6.99 (tie), RB 4.65 vs 4.89 (+4.8%), WR 5.25 vs 5.74 (+8.6%), TE 3.75 vs 3.80 (+1.4%). All players: 4.29 vs 4.56 (+5.8%).

Week 16 by position (real-role): QB 4.92 vs 5.94 (+17.2%), RB 4.61 vs 5.44 (+15.2%), WR 4.76 vs 5.05 (+5.8%), TE 3.64 vs 4.21 (+13.4%). All players: 3.81 vs 4.28 (+11.1%).

Across weeks 12–16 (1,235 real-role games), the model averaged 4.88 vs 5.34 for the last-3 baseline (+8.6%).

The predictions are also shown on a Streamlit app: [ff-ml-predictions.streamlit.app](https://ff-ml-predictions.streamlit.app/).

## 10. Limitations

1. Touchdown spikes are mostly unpredictable, and a median model is too low in TD weeks by design.
2. Backups who suddenly start are underpredicted; the injury features did not fix it.
3. QB feature importance is unreliable (tipped-pass artifact).
4. The live sample is small (five scored weeks, 1,235 real-role games).
5. Sleeper projections were downloaded after the games, so their snapshot time is unverified; a later snapshot would favor Sleeper.
6. Free box-score data only: no play-by-play detail, news or depth charts.
7. Each player's first game of a season is not predicted.
8. Live predictions run before final injury reports.

## 11. Future work

1. **In-game modeling with play-by-play data:** red-zone and goal-line touches, game script, and how usage shifts when a team leads or trails, aimed at touchdown spikes and role changes.
2. **Betting markets:** player prop lines from several sportsbooks and Vegas implied totals, as inputs and as a market baseline, to test whether markets fairly price players' stat lines.
3. A QB model without receiving features; prediction ranges (10th–90th percentile) from the same quantile model; tuned gradient boosting, tuned on 2024 only.

## 12. Reproducing the results

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m src.pipeline.weekly_update                 # next week's predictions
```

Notebooks, in order: `01_load_data` → `02_clean_data` → `04_features` → `05_baselines_models` → `06_feature_importance` → `10_market_baseline` → `07_error_analysis` → `08_live_scoring` → `09_poster_figures`. Every number in this summary comes from a file in [`reports/tables/`](../reports/tables/).

## 13. Disclosures

- The Sleeper and Vegas-tilted baselines were added after the model was frozen and scored on 2025; the model was not changed.
- Week 12 live predictions were made with the earlier mean model, before the freeze.
- Gradient boosting, named in H1, was replaced by median linear regression based on the 2024 check.

See also: [`DECISIONS.md`](DECISIONS.md) (every choice and its alternatives) · [`RESEARCH_LOG.md`](RESEARCH_LOG.md) (dated work log) · [`POSTER_EVIDENCE.md`](POSTER_EVIDENCE.md) (which file backs each poster claim).
