# Research Log

Both partners add an entry at the end of **every** work session, newest at the top. Five minutes is enough. These entries become the raw material for the poster, so write down numbers and surprises while you still remember them.

## Research questions

1. Can a machine learning model using usage, matchup and Vegas features predict weekly PPR points more accurately than a simple recent-form baseline?
2. Which features matter most, and does that differ by position?
3. Where does the model fail?
4. *(Stretch)* How does it compare with expert consensus projections? **Answered 2026-12-05:** tied with Sleeper's projections on 2025 (see that entry).

## Starting hypothesis

*Written 2026-10-15, before any models were trained.*

- **H1 (main):** A gradient boosting model using usage, matchup and Vegas features will have lower MAE than the last-3-week-average baseline on the 2025 test season, for every position.
  - *Null:* the model's MAE is no better than the baseline's.
  - *Test:* `reports/tables/model_comparison.csv` (checkpoint 3), reported in points and percent.
- **H2 (features):** Usage features (target share, snap %, carries, air yards share) will matter more than touchdowns or efficiency stats, because a player's role is more stable week to week than his touchdowns.
  - *Test:* feature importance (checkpoint 5).
- **H3 (by position):** WR/TE: target share and air yards matter most. RB: carries, snap % and implied team total. QB: implied team total and EPA per attempt.
  - *Test:* per-position feature importance panels (checkpoint 5).
- **H4 (failures):** The largest errors will be in weeks 1–3 (little history), multi-touchdown games, and weeks when a teammate at the same position is injured.
  - *Test:* error analysis by week and the weekly "biggest misses" log (checkpoints 4–5).

- 

---

## Entry template (copy for each session)

```
### YYYY-MM-DD · Name · Phase X

**What I did:**
-

**Numbers / results:**
-

**What surprised me:**
-

**Problems or open questions:**
-

**Saved for the poster:** (file paths in reports/)
-

**Next step:**
-
```

---

## Weekly live record (Phase 4)

| Week | Model MAE | Baseline MAE | Biggest miss | Why |
|---|---|---|---|---|
| | | | | |

---

## Entries

### 2026-12-05 · Preston · Phase 7 (market / expert baselines, RQ4)

**What I did:**
- Looked for a stronger outside baseline. Options: Sleeper projections (free public API, past weeks available), FantasyPros (paid key), sportsbook player props (history is mostly paid; props would need converting to fantasy points), Kalshi player markets (only since fall 2025, a few games a week, thin trading). Chose Sleeper + a Vegas-line baseline; props and prediction markets go in future directions
- `notebooks/10_market_baseline.ipynb`: downloaded Sleeper's 2025 weekly PPR projections (weeks 1-18, QB/RB/WR/TE) and mapped Sleeper IDs to GSIS IDs with `nflreadpy.load_ff_playerids()`; saved to `data/raw/sleeper_proj_2025.parquet`
- End of `notebooks/07_error_analysis.ipynb` (`EVAL_SEASON = 2025`): scored the frozen model, the last-3 baseline, Sleeper, and a Vegas-tilted last-3 baseline (last-3 average × implied team total ÷ 2020-24 league average 22.6) on the **same** real-role 2025 games
- Model unchanged; nothing tuned on these numbers. This is a second look at 2025 after the freeze, for new baselines only

**Numbers / results:** (`reports/tables/market_baseline_2025.csv`, 4,013 real-role games with a Sleeper projection = 98% coverage)

| Position | Model | Last-3 avg | Vegas × last-3 | Sleeper | Model vs Sleeper |
|---|---|---|---|---|---|
| QB | 6.52 | 7.27 | 7.62 | 6.83 | +4.6% |
| RB | 5.73 | 6.34 | 6.45 | 5.64 | −1.6% |
| WR | 4.84 | 5.43 | 5.58 | 4.81 | −0.7% |
| TE | 3.79 | 4.31 | 4.33 | 3.86 | +1.9% |
| **ALL** | **4.98** | 5.57 | 5.71 | **5.00** | **+0.5%** |

- The model **ties** an industry projection overall (4.98 vs 5.00); better at QB and TE, slightly worse at RB and WR
- Scaling recent form by the Vegas implied total made the baseline **worse** at every position (5.71 vs 5.57). Vegas information helps only as one input inside the model

**What surprised me:**
- A 26-feature linear model built from free data matches Sleeper's projections, which have access to news, depth charts and expert adjustments

**Problems or open questions:**
- Sleeper projections were downloaded after the games. We can't confirm they are the exact pre-kickoff snapshot. Leak check: the projection equals the actual score (to 0.1) in only 0.8% of games, so these are real projections. If anything, a later snapshot would know more late injury news, which favors Sleeper
- Raw download: 56,124 rows; 89% have no PPR projection and 37% have no GSIS match (deep backups and free agents Sleeper lists); neither affects the comparison because 98% of our scored games matched
- Paired bootstrap (2,000 resamples of games; `reports/tables/market_baseline_bootstrap_2025.csv`): gap = Sleeper's miss − model's miss, + = model better. **Every 95% range includes 0, so every position is a statistical tie.** ALL +0.024 (−0.053 to +0.101); QB +0.317 (−0.036 to +0.672), closest to a real win; RB −0.090 (−0.273 to +0.091); WR −0.032 (−0.143 to +0.071); TE +0.072 (−0.039 to +0.181). With 4,013 games, any true overall gap is smaller than about 0.1 points per game

**Saved for the poster:**
- `reports/tables/market_baseline_2025.csv`
- Claim: "Our model matches Sleeper's expert projections (4.98 vs 5.00 MAE; no statistically clear difference at any position) and beats a Vegas-adjusted baseline"
- `reports/tables/market_baseline_bootstrap_2025.csv`

**Next step:**
- Poster draft

### 2026-12-02 · Preston · Phase 7 (src/ pipeline)

**What I did:**
- Moved the weekly steps into scripts: `src/features/build_features.py` (notebook 04 logic: upcoming rows, all 26 features, injury columns, history flag), `src/models/train.py` (frozen median linear regression per position, Out filter), `src/pipeline/weekly_update.py` (download → clean → features → train → save, with the never-overwrite guard)
- One command from the repo folder: `python -m src.pipeline.weekly_update` (`--skip-download` reuses `data/raw/`; `--out` saves to another path)
- Checked it against the notebooks: with the same raw data it predicted week 13 and matched the committed `predictions/2026/week_13.csv` (same players, max difference ≈ 0)
- Skipped the FLEX ranking: the prediction file is already sorted by projected points, so it adds no information

**Problems or open questions:**
- Notebooks and `src/` now contain the same logic twice; from here on, change it in `src/` first

**Saved for the poster:**
- Reproducibility claim: "anyone can rebuild our weekly predictions with one command"

**Next step:**
- Poster draft: 3-sentence summary, sections, limitations, future directions, QR code

### 2026-12-02 · Preston · Phase 5 (final model: 2025 error analysis + feature importance)

**What I did:**
- Reran `notebooks/07_error_analysis.ipynb` on 2025 with the final model (median linear regression, v2 features, trained 2020-2024). The model was frozen 2026-11-29, so no decisions come from this run. Saved `reports/tables/errors_by_*_2025.csv`, `biggest_misses_2025.csv`, `best_predictions_2025.csv`
- Reran `notebooks/06_feature_importance.ipynb` with the final model (still trained 2020-2023, measured on 2024 real-role). Updated `feature_importance.csv`, `group_importance.csv`, `feature_importance_top10.png`
- Both notebooks now use an explicit v2 feature list (26) and treat `self_out` as an identifier

**Numbers / results: error analysis (2025, real-role, final model):**
- History: 1 game 4.79 (+17.1% vs baseline) · 2 games 4.53 (+11.5%) · 3 games 4.69 (+6.6%) · 4+ games 5.08 (+9.8%). Early weeks still not harder
- Touchdowns: 0 TD 3.58 vs baseline 4.57 (+21.6%, bias +1.58) · 1 TD 7.02 vs 6.64 (−5.7%) · 2 TD 9.46 vs 9.18 (−3.0%) · 3+ TD 12.17 vs 11.74 (−3.7%). No-TD games are 69% of games
- Role change: shrank 5.44 (+13.7%) · stable 4.87 (+10.8%) · grew 5.99 vs 5.95 (−0.6%, bias −5.0): a backup suddenly starting is the one group where the baseline wins
- Backups (model vs baseline): QB −3.1% (63 games), RB +5.9%, TE −0.5%, WR +7.6%. The old mean model lost on backups in 2024 (QB −32.7%, RB −5.5%, WR −12.3%)
- Biggest misses: all TD games. Poster examples: Jahmyr Gibbs wk 12 (15.1 → 55.4, TD spike), Malik Willis wk 17 (3.9 → 31.5, backup QB starting, snap % 29% → 83%), Rico Dowdle wk 5 (5.3 → 32.4, snap % 36% → 67%). Very right: Patrick Mahomes wk 8 (22.0 → 23.0; baseline 28.2). All 10 most accurate 20+ point predictions were QBs

**Numbers / results: feature importance (final model, 2024 real-role):**
- Groups (QB / RB / TE / WR): usage 0.348 / 0.420 / 0.970 / 0.828 · history 0.158 / 0.563 / 0.139 / 0.473 · production 0.090 / 0.346 / −0.003 / −0.005 · efficiency 0.174 / −0.006 / 0.001 / 0.007 · matchup 0.122 / 0.010 / 0.024 / 0.001
- RB, WR, TE top features unchanged in substance: WR season avg, WOPR, snap %; RB season avg, carry share, rushing yards, snap %; TE targets (now #1), season avg, snap %
- **QB panel is an artifact:** top features are receptions, targets, yards per catch. Only 3.2% of QB rows have any reception in the last 3 games (QBs catching their own tipped passes, which the NFL credits as receptions; one catch shows up in up to 3 rows). The median model put huge, opposite-sign weights on these rare values (WOPR +142.8, receptions +32.0, targets −22.5, air yards share −17.7); shuffling them breaks the canceling and looks like importance

**Hypotheses (final model):**
- H2: still supported for WR and TE (usage far ahead); RB: history now slightly ahead of usage, but usage ≫ production and efficiency, so "usage > touchdowns/efficiency" holds. QB: not interpretable (artifact)
- H3: unchanged for RB, WR, TE; QB inconclusive
- H4: TD spikes and role jumps confirmed on 2025; early weeks not supported

**What surprised me:**
- The median model wins big in normal weeks and loses slightly in TD weeks; the net is −10.3%
- It fixed most of the backup weakness
- Permutation importance can be fooled by rare, mostly-zero features with large weights

**Problems or open questions:**
- QB model over-weights receiving features (option 2, a QB-only feature set tested on 2024, deferred; see DECISIONS)

**Saved for the poster:**
- `reports/tables/errors_by_*_2025.csv`, `biggest_misses_2025.csv`, `best_predictions_2025.csv`, `reports/figures/feature_importance_top10.png` (final model, with QB note)

**Next step:**
- Missing poster items (seasons/rows table, last-week scatter, pipeline diagram), `src/`, poster draft

### 2026-12-01 · Preston · Phase 4 (week 12 live results)

**What I did:**
- Refreshed data through 2026 week 12 (notebooks 01 → 02)
- Created `notebooks/08_live_scoring.ipynb`: joins each committed prediction file to actual points once all its games are played, scores only players who played, rebuilds `reports/tables/live_season_record.csv`, and plots `reports/figures/live_week12.png`
- Week 12 predictions were made with the pre-freeze model (mean linear regression, feature set v2) and committed Nov 25, 7:46 pm ET, before kickoff

**Numbers / results (week 12, real-role players, MAE):**

| Position | Games | Model | Baseline 2 | Model vs baseline |
|---|---|---|---|---|
| QB | 28 | 6.36 | 6.68 | −4.8% error |
| RB | 60 | 6.57 | 6.59 | −0.3% |
| WR | 109 | 4.81 | 5.23 | −8.1% |
| TE | 63 | 3.76 | 4.57 | −17.7% |
| ALL | 260 | 5.13 | 5.54 | −7.5% |

- Biggest misses (all touchdown games, normal snap shares 73-75%): Rhamondre Stevenson 10.1 → 42.0 (4 TDs), Jahmyr Gibbs 20.7 → 48.2 (3 rushing TDs; baseline 28.5 was closer), DeVonta Smith 15.9 → 43.0 (2 receiving TDs)

**What surprised me:**
- The live improvement (−7.5%) almost exactly matches the same model's 2025 test result (−7.9%)
- RB was a near tie this week, unlike 2025 (−7.8%)

**Problems or open questions:**
- One week is a small sample (QB only 28 games); it supports the 2025 result rather than replacing it
- All three biggest misses were TD spikes, consistent with H4

**Saved for the poster:**
- `reports/figures/live_week12.png`, `reports/tables/live_season_record.csv` ("real-world test" figure)

**Next step:**
- Predict week 13 with the frozen median model + Out filter; commit before Thursday's first game

### 2026-11-29 · Preston · Phase 5 (v3 tests, model choice, freeze)

**What I did:**
- Downloaded weekly injury reports (`nfl.load_injuries`, 2020-2026, weeks 1-12 of 2026 covered) in notebook 01
- Built injury candidates in notebook 04: `teammates_out` (same-position teammates ruled Out), `vacated_tgt_share` and `vacated_car_share` (their recent shares, from their last game before the missed week via `merge_asof`), `starting_qb_out` (an Out QB averaging 20+ attempts), and `self_out` (player himself Out; identifier for the live filter). 15.7% of player-games had a same-position teammate Out
- Notebook 05: made v2 explicit (`FEATURES_V2`, 26 features), ran an ablation and a model comparison on the 2024 check, froze the final model, rescored 2025 once
- Added a guard so a week's prediction file can never be overwritten

**How we tested:** every feature set and model trained on 2020-2023 and scored on 2024 real-role players with the same function (MAE by position and overall). Keep a feature change only if it lowers overall MAE; ties go to the simpler option. 2025 untouched until the model was frozen, then scored once.

**Numbers / results:**
- Ablation (linear regression, 2024 real-role ALL MAE): v2 5.080 · − efficiency 5.090 · + injury 5.093 · + starting QB out 5.080 · + injury + QB out 5.093 · − efficiency + injury + QB out 5.105
- Model choice (v2, 2024 real-role): median linear **4.999** · gradient boosting (absolute error) 5.049 · mean linear 5.080
- **2025 test, final model (median linear), real-role:** ALL 4.98 vs Baseline 2 5.55 (−10.3%); QB 6.74 (−8.7%), RB 5.67 (−9.4%), WR 4.81 (−10.8%), TE 3.75 (−12.0%). All players: 4.26 vs 4.72 (−9.7%)
- Other models on 2025 real-role ALL: mean linear 5.11, gradient boosting 5.20, Baseline 1 6.55

**What surprised me:**
- Injury features gave no net gain: they helped WRs a little but hurt TEs
- Switching what the model aims for (median instead of mean) beat every feature change; it fixed the bias from the error analysis
- Median is slightly worse for QBs, whose scores are less skewed

**Problems or open questions:**
- Week 12 live predictions came from the earlier mean-linear model (committed before kickoff); week 13 on uses the frozen median model
- Red-zone share not built (future direction)

**Saved for the poster:**
- `reports/tables/v3_ablation_2024.csv` (with vs without injury features), `reports/tables/model_choice_2024.csv`, updated `model_comparison.csv` / `_wide.csv`, updated `reports/figures/mae_by_position.png`

**Next step:**
- Rerun notebook 07 on 2025 with the final model; start `src/`

### 2026-11-27 · Preston · Phase 5 (error analysis: results)

**What I did:**
- Created `notebooks/07_error_analysis.ipynb`: model (linear regression, trained 2020-2023) vs Baseline 2 on 2024, broken down by amount of history, touchdowns scored, role change, and player type; listed the 15 biggest misses
- Saved `reports/tables/errors_by_history_2024.csv`, `errors_by_tds_2024.csv`, `errors_by_role_change_2024.csv`, `errors_by_player_type_2024.csv`, `biggest_misses_2024.csv`

**Numbers / results (2024, real-role players unless noted; bias = average of prediction − actual):**

Early weeks (games of history this season):

| History | Games | Model MAE | Baseline MAE | Bias | Model vs baseline |
|---|---|---|---|---|---|
| 1 game | 326 | 4.88 | 5.44 | +0.28 | +10.3% |
| 2 games | 332 | 5.21 | 5.66 | −0.43 | +8.0% |
| 3 games | 340 | 4.74 | 4.81 | +0.09 | +1.5% |
| 4+ games | 3,091 | 5.13 | 5.51 | −0.30 | +6.9% |

Touchdowns scored that game (QBs include TD passes):

| TDs | Games | Model MAE | Baseline MAE | Bias | Model vs baseline |
|---|---|---|---|---|---|
| 0 | 2,815 | 4.09 | 4.51 | +2.47 | +9.3% |
| 1 | 859 | 6.05 | 6.53 | −4.63 | +7.3% |
| 2 | 287 | 9.26 | 9.23 | −8.81 | −0.4% |
| 3+ | 128 | 11.22 | 10.83 | −11.04 | −3.6% |

- Model MAE by TDs and position (0 / 1 / 2 / 3+): QB 8.52 / 3.85 / 4.32 / 9.67 · RB 4.62 / 5.35 / 12.04 / 19.02 · TE 3.13 / 6.76 / 14.24 / 32.82 · WR 4.07 / 7.15 / 16.52 / 32.35
- 2+ TD games are 10% of games but about 20% of total error; games with any TD are 31% of games and about 45% of error

Role change (this game's snap % minus last-3 average; ±25 points; injury proxy):

| Role | Games | Model MAE | Baseline MAE | Bias | Model vs baseline |
|---|---|---|---|---|---|
| shrank | 295 | 6.09 | 6.15 | +5.05 | +1.1% |
| stable | 3,596 | 4.96 | 5.35 | −0.45 | +7.3% |
| grew | 198 | 5.91 | 6.44 | −4.19 | +8.2% |

Player type (all players), model vs baseline: real-role QB +8.7%, RB +4.5%, TE +6.5%, WR +7.5%; backups QB −32.7% (67 games), RB −5.5%, TE +4.0%, WR −12.3%

Biggest misses: all 15 were touchdown games (14 with 2+ TDs), all large underpredictions. Poster candidates (saved in `docs/POSTER_EVIDENCE.md`): Jauan Jennings 2024 wk 3 (8.1 → 46.5; 3+ TDs, snap % 52% → 85%), Zach Charbonnet wk 14 (8.1 → 38.3; snap % 38% → 80%), Ja'Marr Chase wk 10 (17.2 → 55.4; 3+ TDs)

**Hypothesis H4 (biggest misses in early weeks, multi-TD games, teammate injuries):**
- Multi-TD games: **strongly supported.** Error rises steeply with TDs, bias flips from +2.5 to −11, and at 2+ TDs the model is no better than the baseline
- Teammate injuries (role-change proxy): **supported.** Both role jumps (bias −4.2) and role drops (+5.1) have higher error than stable roles
- Early weeks: **not supported.** Players with 1-3 games of history are no harder to predict, and the model's edge over the baseline is largest with 1 game

**What surprised me:**
- Early weeks aren't a problem; the model makes up for thin history with Vegas lines and role features
- The model loses to the baseline on backups at QB, RB and WR, even though bias is near zero (it predicts a middle value for players who usually score near 0)
- For QBs the pattern reverses: a 0-TD game is the hardest to predict, because their normal is 1-2 TDs

**Problems or open questions:**
- Role change uses this game's snap %, so it's an analysis-only proxy; real injury reports are needed for a usable feature
- "Role shrank" is often an in-game injury, which no pre-game data can predict
- Snap-% jumps in the poster examples suggest teammates were out; verify the injury news before stating a cause

**Saved for the poster:**
- `reports/tables/errors_by_*_2024.csv`, `biggest_misses_2024.csv` (rerun on 2025 after the model freeze)

**Next step (v3 candidates, each decided on the 2024 check):**
- Red-zone / goal-line opportunity share (targets TD error, the largest source)
- Injury features: teammate out, vacated target/carry share (targets "role grew")
- Median-predicting model (absolute-error loss): fantasy points are right-skewed, so a mean-predicting model guesses too high in typical games and on backups, while MAE rewards the median
- From feature importance: drop efficiency features; add a QB rushing feature

### 2026-11-27 · Preston · Phase 5 (error analysis: how we tested)

**Goal:** Find where the model fails, to test H4 (early weeks, multi-TD games, teammate injuries), without using the 2025 test season.

**Data:**
- Models trained on 2020-2023, analysis on 2024. These results decide tomorrow's v3 changes, so they can't come from 2025. After the model freeze, the same notebook is rerun with `EVAL_SEASON = 2025` for the poster (no decisions are made from that run)
- Same rows as all other results: games with history (`history_flag == "ok"`), played games only (`is_upcoming == 0`); breakdowns use real-role players (`offense_pct_last3` ≥ 0.25) except the player-type table, which covers all players
- What actually happened in each game (rushing, receiving and passing TDs; this game's snap %) was joined from `player_weeks_clean.parquet`. These columns are used **only to group the errors afterward**, never as model inputs, so there's no leakage

**Model:** Identical to the final model (linear regression per position, median fill + missing flags, all-blank features skipped). Baseline 2 (last-3 average) is scored on exactly the same games.

**Measures, per group:**
- Games (sample size), model MAE, baseline MAE
- Bias = average of (prediction − actual): positive = too high, negative = too low. MAE hides direction; bias shows it
- Model vs baseline % = (baseline MAE − model MAE) ÷ baseline MAE: whether the model still beats the baseline in that situation

**Breakdowns:**
1. **Early weeks:** games of history this season (1, 2, 3, 4+), counted from each player's game order. Week 1 isn't included (dropped by Decision 2)
2. **Touchdowns:** TDs scored that game (0, 1, 2, 3+), rushing + receiving; QBs also get TD passes. Also split by position
3. **Role change (injury proxy):** this game's snap % minus the last-3 average. Big jumps (≥ +25 points) usually mean a teammate was out; big drops (≤ −25) often mean the player was hurt during the game or benched. Used because injury data isn't in the project yet
4. **Player type:** position × real-role vs backup
5. **Biggest misses:** the 15 largest absolute errors among real-role players, with TDs and snap % shown to explain each

**Limitations:**
- Role change is a proxy based on this game's snap %, not actual injury reports
- Some groups are small (e.g. 128 games with 3+ TDs, 67 backup-QB games), so their numbers are less certain
- Results describe the 2020-2023 model on 2024, not the final model; the 2025 rerun will confirm them

### 2026-11-26 · Preston · Phase 5 (feature importance: how we tested)

**Goal:** Measure which features and feature groups the model relies on, by position, to test H2 and H3, without using the 2025 test season.

**Data:**
- Models trained on 2020-2023, importance measured on 2024 (the tuning/validation season). 2025 is untouched, because tomorrow's feature changes are decided from these results, and decisions must not come from the test set
- Same rows as all other results: only games with history (`history_flag == "ok"`), played games only (`is_upcoming == 0`)
- Training uses all players; importance is measured on real-role players only (`offense_pct_last3` ≥ 0.25), the headline group

**Model:** Identical to the final model: linear regression, one per position, blanks filled with the training median plus "was missing" flags; features that are 100% blank for a position are skipped (EPA/att for non-QBs). Using the same model ensures we measure the importance of the model we actually report. Check: baseline 2024 MAEs matched notebook 05 (QB 6.27, RB 5.49, TE 3.86, WR 5.22).

**Method: permutation importance**
1. Score the model on 2024 (MAE)
2. Shuffle one feature's values randomly across rows, so it becomes noise but keeps its normal range of values
3. Predict again and score; importance = shuffled MAE − normal MAE (points of accuracy lost)
4. Repeat 10 times with different shuffles and average (fixed random seed 42, so results are reproducible); the std shows how stable the estimate is
- No retraining: only inputs are scrambled, so the result describes what this trained model depends on

**Group importance:** Shuffling one feature underestimates correlated features, because related features cover for it (e.g. targets, receptions, WOPR). So we also shuffled whole groups at once, keeping each row's group values together: history (3 features), usage (9), production (4), efficiency (4), matchup/context (6). Every feature is in exactly one group (checked in code). This is the version used to judge H2.

**Why permutation importance instead of regression coefficients:** coefficients depend on each feature's scale (snap % is 0-1, passing yards in the hundreds), so they can't be compared directly; permutation importance is in one unit for every feature, points of MAE.

**Limitations:**
- Importance is measured on the 2020-2023 model, not the final model trained on 2020-2024 (expected to be very similar)
- Shows what the model uses, not what causes fantasy points
- Values near 0 can be slightly negative from random shuffle noise; treat anything within about one std of 0 as "not used"

### 2026-11-26 · Preston · Phase 5 (feature importance: results)

**What I did:**
- Created `notebooks/06_feature_importance.ipynb`: permutation importance for each feature and for each feature group, per position, on 2024 real-role players (models trained on 2020-2023)
- Saved `reports/tables/feature_importance.csv` and `reports/tables/group_importance.csv`

**Numbers / results (MAE increase in PPR points when scrambled):**

Group importance:

| Group | QB | RB | TE | WR |
|---|---|---|---|---|
| usage | 0.157 | 0.446 | 0.987 | 1.023 |
| history | 0.128 | 0.438 | 0.151 | 0.362 |
| production (yards/TDs/INTs) | 0.155 | 0.299 | 0.002 | -0.002 |
| matchup/context | 0.167 | 0.085 | 0.041 | 0.016 |
| efficiency | 0.094 | 0.004 | 0.013 | 0.014 |

Top features by position:
- QB: season avg (0.182), rushing yards (0.164), carry share (0.098), carries (0.091), receptions (0.088), implied total (0.079), snap % (0.069), yards per carry (0.047), EPA/att (0.041), last-3 avg (0.034)
- RB: season avg (0.527), carry share (0.376), rushing yards (0.273), snap % (0.160), targets (0.154), last game (0.125), carries (0.105), implied total (0.064)
- TE: season avg (0.379), snap % (0.228), targets (0.134), receptions (0.098), WOPR (0.078), carry share (0.077), air yards share (0.039)
- WR: season avg (0.668), WOPR (0.262), snap % (0.189), receptions (0.130), target share (0.064), last-3 avg (0.054), last game (0.028)

**Hypotheses:**
- H2 (usage > touchdowns/efficiency): **supported for WR, TE and RB.** Usage is the top group (WR 1.02, TE 0.99, RB 0.45, tied with history), and efficiency is near zero (≤ 0.014). **Not supported for QB:** all five groups are between 0.09 and 0.17.
- H3 (different top features by position):
  - WR: supported (WOPR, i.e. target and air-yards share, plus snap %)
  - RB: mostly supported (carry share, rushing yards, snap %; implied total only #8)
  - TE: partly supported (snap % and targets lead; air yards share small)
  - QB: not as predicted. Rushing (yards, carry share, carries) matters most after season average; implied total #6, EPA/att #9

**What surprised me:**
- QB rushing is the most important QB signal after season average
- Season average beats last-3 average at every position; recent form adds little once the season average is known
- In the single-feature table, usage features each look small, but as a group they are the largest. They're correlated and cover for each other when only one is scrambled

**Problems or open questions:**
- `receptions_last3` ranks #5 for QBs (0.088), which is suspicious since QBs rarely catch passes. Check before trusting it
- Efficiency features are near zero outside QB: candidates to drop (test on 2024)
- Importance here is for the 2020-2023 model on 2024, not the final model trained through 2024

**Saved for the poster:**
- `reports/tables/feature_importance.csv`, `reports/tables/group_importance.csv`

**Next step:**
- Top-10 features figure (one panel per position), then error analysis (H4)
- v3 candidates from this step: QB designed-run/rush-share feature; test dropping efficiency features

### 2026-11-25 · Preston · Phase 4 (week 12 predictions)

**What I did:**
- Retrained linear regression (one model per position) on every played game, 2020 through 2026 week 11
- Predicted week 12 for every player who played in the last 3 weeks; saved `predictions/2026/week_12.csv` with our prediction, the Baseline 2 (last-3 average) prediction, and a real-role flag
- Committed at Wed Nov, 25 at 7:46 pm ET (before the first week 12 game, Wed 8:00 pm ET)

**Numbers / results:**
- 

**What surprised me:**
- 

**Problems or open questions:**
- Some predicted players may end up inactive; only players who actually play will be scored
- Live model trains on 2026 games too (updates Decision 1's "retrain on 2020-2025"); add to DECISIONS.md

**Saved for the poster:**
- `predictions/2026/week_12.csv` (first live prediction; commit timestamp proves it was made in advance)

**Next step:**
- After week 12 finishes: score it (MAE by position, model vs Baseline 2, real-role and all players), start `reports/tables/live_season_record.csv`, note the 3 biggest misses
- Before week 13: move the weekly steps into `src/pipeline/weekly_update.py`

### 2026-11-25 · Preston · Phase 4 prep (upcoming-week rows)

**What I did:**
- Refreshed data (notebooks 01 → 02) through 2026 week 11
- Added a cell to `04_features` (after cell 0) that adds a placeholder row for each player's next game: finds the next unplayed week automatically (earliest 2026 regular-season week with no final score), takes every player who played in the last 3 weeks, attaches his team's upcoming game (opponent, home/away, rest days, Vegas total, spread, implied total), and marks it `is_upcoming = 1`
- The existing feature cells fill these rows automatically, because every feature uses only earlier games (`shift(1)`)
- Added `is_upcoming` to the saved identifier columns

**Numbers / results:**
- Predicting week 12 · 457 upcoming player-games added (QB 51 · RB 115 · WR 188 · TE 103)
- Spot check: upcoming rows have `last3`, `implied_total` and opponent features filled; `fantasy_points_ppr` blank (not played yet)

**What surprised me:**
- No new feature code was needed; the shift-based features handle future games on their own

**Problems or open questions:**
- Players who end up inactive or injured still get a prediction; only players who actually play will be scored
- Must run on Tuesday/Wednesday after Monday Night Football; mid-weekend, part of the week is already played

**Saved for the poster:**
- Nothing new yet (this is groundwork for the live 2026 test)

**Next step:**
- Notebook 05: retrain on all played games, predict the upcoming week, save `predictions/2026/week_12.csv`, commit before Wednesday's (Thanksgiving schedule) first game

### 2026-11-20 · Preston · Phase 3 (baselines and models)

**What I did:**
- Created `notebooks/05_baselines_models.ipynb`: dropped first games of each season (`history_flag == "ok"`), split by season (train 2020-2024, test 2025), scored all models with one function on the same rows
- Baselines: last game's points; last-3-game average
- Models (one per position): linear regression (median fill + missing flags), gradient boosting (default settings)
- Checked model choice on 2024 (trained on 2020-2023) before trusting the 2025 result
- Saved `reports/tables/model_comparison.csv`, `model_comparison_wide.csv`, `reports/figures/mae_by_position.png`

**Numbers / results (2025 test, MAE in PPR points, real-role players):**
- Baseline 1 (last game) 6.55 · Baseline 2 (last 3) 5.55 · Gradient boosting 5.21 · **Linear regression 5.11**
- Linear vs Baseline 2: QB 7.38 → 6.65 (−9.9%) · RB 6.27 → 5.78 (−7.8%) · WR 5.39 → 5.01 (−7.1%) · TE 4.26 → 3.91 (−8.2%) · ALL −7.9%
- All players: Baseline 2 4.72 → linear 4.44
- 2024 check (real-role): linear beat boosting at every position (QB 6.27 vs 6.58, RB 5.49 vs 5.55, TE 3.86 vs 3.97, WR 5.22 vs 5.27)

**What surprised me:**
- Linear regression beat gradient boosting everywhere; most of the signal is simple and additive
- QBs improved the most (−9.9%), possibly from the passing / EPA-per-attempt features
- Averaging 3 games beats last game alone by about 15%

**Problems or open questions:**
- Gradient boosting was untuned; tuning on 2024 could close the gap (Phase 5 improvement)
- Gains are modest (~8%) because fantasy points are noisy; check that the gain isn't luck (how often the model beats the baseline on the same game)
- Gradient boosting crashed on features that are 100% blank for a position (EPA/att for non-QBs); fixed by skipping those columns per position

**Saved for the poster:**
- `reports/tables/model_comparison_wide.csv` (main results table)
- `reports/figures/mae_by_position.png` (Results figure)

**Next step:**
- Gate passed (model beats Baseline 2 at every position): retrain on 2020-2025 and start live predictions (Phase 4)

### 2026-11-16 · Preston · Phase 2 (features v2)

**What I did:**
- Replaced total EPA with EPA per attempt over the last 3 games (`epa_per_att_last3`): sum of EPA ÷ sum of attempts; blank under 20 attempts (see DECISIONS.md)
- Added history features: last game's points (`fantasy_points_ppr_last1`, needed for Baseline 1) and season-to-date average (`fantasy_points_ppr_season`)
- Added efficiency features over the last 3 games: catch rate, yards per catch, yards per carry (sum ÷ sum, blank when nothing to divide by)
- Added team pass attempts per game (`team_att_avg`, earlier games this season only) and the Vegas game total (`total_line`)
- Reorganized `feature_cols` into groups: history, usage, role, passing, efficiency, team/opponent, game context
- Feature set v2: 26 features, saved to `data/processed/features.parquet`

**Numbers / results:**
- `epa_per_att_last3` for QBs: mean 0.037, range -1.655 to 0.851;
- Leakage check (Justin Jefferson, 2020 week 6): last1 = 5.3 (week 5 score 5.3), last3 = 16.7 , season = 12.4 
- `team_att_avg`: mean 33.7 pass attempts per game

**What surprised me:**
- ___

**Problems or open questions:**
- Linear regression can't use blank values; fill them (e.g. EPA per attempt → 0) before Phase 3
- Still to decide with Faraz: early-season weeks with no history; whether to score only real-role players
- A backup QB who suddenly starts has almost no history, so expect big misses there (H4)

**Saved for the poster:**
- Feature list by group (for the checkpoint 2 feature table)

**Next step:**
- Decide the open questions at the weekly sync, then start baselines and first models (Phase 3)

### 2026-10-29 · Preston · Phase 2 (Things to consider)

**What I did:**
- Did a run through of our code base to see where things stand. Before progressing to phase 3. 

**Where things stand:**
- In phase 1 we loaded and cleaned the data, filtered it to the positions we wanted, and merged player id's and snap counts. Then we explored the data and founds correlations between a players previous week points and the amount of points they had the next week =. 

- In phase 2 we built 13 features using 3-game averages, an opponent features and game context. The leakage test also passed.

**What surprised me:**
- We still need to add some more features, but at the same time we dont want to over parameterize the model.

- We need to save some of the new computed metrics into parquet files.

- Roadmap features stil missing: season-to-date average, efficiency stats (catch rate, yards per catch, yards per carry), team pass attempts and game total.

**Problems or open questions:**
- Train/test split: still “to decide”.

- Early weeks: history resets every season, which is why 11% of rows are blank. One option is to carry over last season’s averages, however this can't be done for rookies.

- Which players get scored: decide this before Phase 3. A quarter of RB/WR/TE games score 1.4 points or less. Those backups are easy to predict, so they make every model’s MAE look good. Either score only real-role players (e.g. last-3 snap % ≥ 25%) or report both groups.

**Housekeeping:**
- DATA_DICTIONARY.md still lists only 1 column.

- No ROADMAP.md boxes are ticked.

- The checkpoint 1 table and the last-week scatter plot aren’t saved in reports/.


### 2026-10-29 · Faraz · Phase 2 (features)

**What I did:**
- Created `notebooks/04_features.ipynb` and saved feature set v1 to `data/processed/features.parquet` (gitignored)
- 13 features: 3-game averages of PPR points, targets, receptions, carries, snap %; 3-game averages of target share, air yards share, WOPR, carry share; opponent PPR allowed to the position (earlier weeks this season); implied team total, home/away, rest days

**Numbers / results:**
- Leakage test passed: checked Justin Jefferson 2020 by hand; each week's feature uses only earlier games (week 6: scored 39.6, feature = 16.7 from weeks 3-5)
- 4,141 rows (each player's first game of a season) have no history → blank `_last3` features
- Opponent PPR allowed per game, all players at the position combined: QB 16.9 · RB 22.3 · WR 34.1 · TE 12.2

**What surprised me:**
- Early-season opponent averages are extreme (WR range 6 to 79) because they're based on 1-2 games

**Problems or open questions:**
- How to handle week-1 rows with no history (drop, or fill with last season's averages)
- Vegas lines, home/away and rest days are known before kickoff, so they need no lagging

**Saved for the poster:**
- Feature list (above) for the Methods section

**Next step:**
- Train baselines and a first model (Phase 3)

### 2026-10-29 · Faraz · Phase 1

**What I did:**
- Created `notebooks/02_clean_data.ipynb`: loads the raw files, cleans player stats, merges in snap counts and schedules
- Saved the combined table to `data/processed/player_weeks_clean.parquet` (gitignored)

**Numbers / results:**
- 119,897 raw rows → **37,313** QB/RB/WR/TE regular-season player-weeks (WR 15,606 · RB 9,764 · TE 7,800 · QB 4,143)
- Snap merge: 185 snap rows had no GSIS ID match; **38 player-weeks (0.1%) have no snap data**
- Schedule merge: 0 rows missing Vegas lines; home share 0.50 (team abbreviations match)
- Final table: 37,313 rows × 161 columns, with new columns `is_home`, `rest_days`, `implied_total`

**What surprised me:**
- The ID translation worked almost perfectly; only 0.1% of player-weeks are missing snap %

**Problems or open questions:**
- Decide at modeling time whether to drop or fill the 38 rows with no snap %

**Saved for the poster:**
- Row counts for the Data section table (above)

**Next step:**
- Exploration notebook: points by position, last week vs this week correlation, leakage columns

### 2026-10-29 · Faraz · Phase 1 (exploration)

**What I did:**
- Created `notebooks/03_exploration.ipynb` using the clean table (37,313 player-weeks)
- Summarized PPR points by position and made a box plot
- Measured how well last week's points predict this week's, by position
- Checked same-week stats for target leakage

**Numbers / results:**
- Average PPR points per game: QB 13.9 · RB 7.8 · WR 7.4 · TE 5.5
- Spread (std): QB 9.2 · RB 8.0 · WR 7.8 · TE 6.0
- 25% of RB/WR/TE games score 1.4 points or less (lots of backups with tiny roles)
- Highest single games: WR 57.9 · RB 56.2 · QB 51.9 · TE 45.6
- Last-week correlation (within season): QB 0.40 · RB 0.50 · WR 0.44 · TE 0.40 · all 0.50

**What surprised me:**
- QBs are the LEAST predictable from last week (0.40), even though they score the most
- RBs are the most predictable (0.50), likely because workload (carries, snaps) is steady
- Pooling all positions inflates correlations (all = 0.50) and can flip signs: interceptions correlate +0.13 with points only because QBs throw them and QBs score more. Always report by position.

**Key insight:**
- A player's role drives his points: WR1s outscore WR3s, starting QBs outscore backups. Past snap % and target share show the role a player has had; depth charts show role changes before they happen (e.g. a backup moving up after an injury). Role features should be the core of the model.

**Leakage:**
- All same-week stats are leakage because fantasy points are calculated from them: `fantasy_points` (0.96), same-week snaps (0.63), receiving yards (0.59), receptions (0.58), targets (0.50), etc. Only past values (last week, 3-week averages) can be features.

**Problems or open questions:**
- Should we filter out low-role players (e.g. under ~25% snap share) or report them separately?
- Depth charts must be the version known before each game, to avoid leakage

**Saved for the poster:**
- `reports/figures/ppr_by_position.png`
- Last-week correlation table (above)

**Next step:**
- Feature engineering: 3-week averages of points, targets, snap %, carries

### 2026-10-16 · Preston · Phase 1

**What I did:**
- Downloaded schedules and snap counts for 2020-2026, plus the player ID table (`load_players`)
- Saved to `data/raw/` as Parquet: `schedules_2020_2026`, `snap_counts_2020_2026`, `player_ids` (gitignored)

**Numbers / results:**
- Schedules: 1,965 games (includes unplayed 2026 games, which already have Vegas lines)
- Snap counts: 164,986 rows; latest 2026 week: 5
- `offense_pct` is on a 0-1 scale
- Snap rows with no PFR ID: 0
- Players with both a GSIS and a PFR ID: 22,689

**What surprised me:**
- Snap counts use Pro Football Reference IDs (`pfr_player_id`), not the NFL GSIS IDs (`player_id`) used in player stats, so the tables can't be merged directly. The player ID table works as a translator. However it looks like all players have both a PFR and GSIS. Will have to see when doing merging.

**Problems or open questions:**
- Some snap rows may not match a GSIS ID. Count them after the merge and record how we handle them (DECISIONS.md: missing snap counts)
- Snap counts include defense and special teams; filter to QB/RB/WR/TE

**Saved for the poster:**
- Nothing yet (raw data only)

**Next step:**
- Combine the tables, filter to QB/RB/WR/TE, remove junk rows, merge snap counts through the ID table

### 2026-10-15 · Preston · Phase 1

**What I did:**
- Created `notebooks/01_load_data.ipynb`
- Downloaded weekly player stats for 2020-2026 with `nflreadpy.load_player_stats(summary_level="week")`
- Saved to `data/raw/player_stats_week_2020_2026.parquet` (gitignored)
- Essentially work flow is for parquet files --> run script to load data and save as parquet if parquet files dont exist --> save data as parquet files locally --> refer to locally saved data in code to use data when data is not saved as variable in memory.
- Parquet file is constantly updated to hold most recent data, since data is saved as a parquet file each time load data script is ran, so no need to worry about old data bieng the only kind avaliable, all data within the range should be availible even when its brand new.

**Numbers / results:**
- 117,956 rows x 150 columns, 7 seasons (2020-2026), 4,301 unique players
- Latest 2026 week available: 5
- Regular-season rows: 112,865 · playoff rows: 5091
- Rows with a blank `player_id` (junk rows): 136

**What surprised me:**
- Low amount of blank player_id rows so most rows of data that fit the filter of offensive players can provide some value.

**Problems or open questions:**
- The table includes playoffs and every position. Decide during cleaning whether to keep regular season only (record in DECISIONS.md)

**Saved for the poster:**
- Nothing yet (raw data only)

**Next step:**
- Download schedules, snap counts and the player ID table

### 2026-10-08 · (Name) · Phase 1

**What I did:**

- Explored `stats_player_week_2026.csv` (weeks 1-4): 4,449 rows, 150 columns; 1,436 rows are QB/RB/WR/TE (474 players)

**Numbers / results:**
- Average PPR points per game differs a lot by position; QBs score most
- Last week's points correlate about **0.5** with this week's points (0.52, measured on half-PPR before we switched to PPR; recheck with PPR)

**What surprised me:**
- Each week has one blank junk row with no player ID; a season-totals file had a fake "64 games" row

**Problems or open questions:**
- 4 weeks isn't enough to train on; need 2020-2025

**Saved for the poster:**
- (add screenshots of the exploration outputs)

**Next step:**
- Download 2020-2025 weekly stats, schedules and snap counts

