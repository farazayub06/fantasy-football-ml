# Project Roadmap: Fantasy Football ML

**Goal:** Predict every QB, RB, WR and TE's **PPR fantasy points** each week, test whether machine learning beats simple baselines, and present the findings on a research poster at the gala.

**Team roles**

| | Partner A: Data & Features | Partner B: Modeling & Evaluation |
|---|---|---|
| Owns | Downloading, cleaning, merging data; building features | Baselines, models, metrics, error analysis |
| Repo folders | `data/`, `src/features/`, `notebooks/01-03` | `src/models/`, `notebooks/04-07`, `predictions/` |
| Poster sections | Data, Features, Methods | Results, Discussion, Limitations |

Replace "Partner A" and "Partner B" with your names. Both of you share the research log, the weekly sync and the final poster.

**How to read this file**

- `- [ ]` tasks are checkboxes. Tick them as you finish, or turn each phase into a GitHub Issue.
- 🔬 **Research checkpoint** = stop and save evidence for the poster. Each one says exactly what to save and where.
- Dates assume you start the week of **Oct 12, 2026** and work weekly. Shift them if your schedule differs.
- **Updated Nov 25:** everything is due **Thu Dec 3**; the research gala is **Fri Dec 11**. Phases 4-8 now follow the final-stretch schedule below.
- **Updated Dec 5:** submission extended to **Sun Dec 6, 11:59 pm**.

---

## Final-stretch schedule (updated Nov 25)

**Evidence plan**
- **Headline:** the 2025 test season. It was never used for tuning or choosing models (all of that was done on 2024), so it's an honest out-of-sample result.
- **Live test:** week 12 of 2026 (made with feature set v2, committed before kickoff on Nov 25), scored Tue Dec 1. One week is a small sample, so it supports the 2025 result rather than replacing it.
- **Gala:** a live demo of predictions for the upcoming week's games.

| Date | Work | Phase |
|---|---|---|
| Wed 11/25 | Week 12 predictions committed before kickoff ✔; roadmap updated | 4 |
| Thu 11/26 - Fri 11/27 | Feature importance per position (H2, H3); error analysis by position, week and player type, plus 2-3 player examples (H4) | 5 |
| Fri 11/27 - Sat 11/28 | Improvements, decided on the 2024 check only: injury features (teammate out, vacated targets), red-zone share, tuned gradient boosting. Pick feature set v3 | 5 |
| Sun 11/29 | **Freeze the model.** Rescore 2025 once with the final version; update the results table and figure. Start `src/` | 5 → 7 |
| Mon 11/30 | Finish `src/` (pipeline reproduces `week_12.csv`). Missing poster items: seasons/rows table, last-week scatter, pipeline diagram | 7 |
| Tue 12/1 | Score week 12 (live record + figure). Predict week 13 with the frozen model. Write poster sections | 4, 7 |
| Wed 12/2 | Full poster draft; outside reader; README results; every `docs/POSTER_EVIDENCE.md` row filled | 7 |
| Sat 12/5 | Outside baselines (RQ4): Sleeper projections + Vegas-tilted baseline on 2025 ✔ (model 4.98 vs Sleeper 5.00) | 5 |
| **Sun 12/6** | **Final checks; submit everything by 11:59 pm** (deadline extended from Thu 12/3) | 7 |
| Fri 12/4 - Thu 12/10 | Pitch, walkthrough, Q&A prep, QR code. Score week 13 (around Tue 12/8). Commit week 14 predictions before Thu 12/10 for the live demo | 8 |
| **Fri 12/11** | **Research gala** | 8 |

---

## Research questions

Write these on the first page of the research log. Every phase answers part of them.

1. **Main question:** Can a machine learning model using usage, matchup and Vegas features predict weekly PPR points more accurately than a simple recent-form baseline?
2. Which features matter most, and does that differ by position (QB, RB, WR, TE)?
3. Where does the model fail? (Injuries, touchdowns, rookies, early-season weeks?)
4. *(Stretch)* How does the model compare with expert consensus projections? · done Dec 5: ties Sleeper (4.98 vs 5.00)

---

## Phase 0: Setup (Week 1 · Oct 12-18)

**Both together**
- [x] Create the GitHub repo `fantasy-football-ml` and add each other as collaborators
- [x] Copy in this file, `docs/RESEARCH_LOG.md`, `docs/POSTER_EVIDENCE.md` and `docs/DECISIONS.md`
- [x] Set up the folder structure (bottom of this file)
- [x] Agree on a weekly sync time (30 min) and a rule: **every work session ends with a commit and a research log entry**
- [x] Write the research questions into the research log

**Partner A**
- [x] Set up VS Code with the Python and Jupyter extensions, clone the repo, create a `.venv` and `pip install -r requirements.txt` (steps in `README.md`)
- [x] Test loading data with `nflreadpy` (`pip install nflreadpy`, then `.to_pandas()` on results)

**Partner B**
- [x] Write the first version of `README.md`: one paragraph on the project, the research questions, how to run it
- [x] Add a `.gitignore` that excludes `data/raw/` and `.venv/` (large files don't belong in Git)
- [x] Do the same VS Code setup as Partner A, and add any new package you use to `requirements.txt`

> 🔬 **Research checkpoint 0: Starting point**
> - Log entry: why you chose this project, what you expect to find, your current ML experience
> - Save your **hypothesis** in writing now, e.g. "We expect usage stats like target share to matter more than touchdowns." Being right or wrong is a poster finding either way.

---

## Phase 1: Data collection & exploration (Weeks 1-2 · Oct 12-25)

**Partner A**
- [x] Download weekly player stats for **2020-2026** (`stats_player_week`)
- [x] Download **schedules** (one file) and **snap_counts** for 2020-2026
- [x] Combine all seasons into one table; filter to QB, RB, WR, TE
- [x] Remove junk rows (blank `player_id`: one appears per week)
- [x] Write `data/DATA_DICTIONARY.md`: every column you keep, what it means, where it came from

**Partner B**
- [x] Explore the combined data in `notebooks/02_exploration.ipynb`: `shape`, `info()`, `isnull().sum()`, `duplicated().sum()`, `value_counts()`
- [x] Plot the distribution of weekly PPR points by position
- [x] Measure how well last week predicts this week (correlation by position; an early half-PPR check on 2026 weeks 1-4 gave about **0.5** overall)
- [x] List every column that would cause **target leakage** (same-week stats)

> 🔬 **Research checkpoint 1: The data**
> Save to `reports/figures/` and `reports/tables/`, then log it:
> - **Table:** number of seasons, rows, players and columns after cleaning
> - **Figure:** PPR points distribution by position (box plot or histogram)
> - **Figure:** last week vs this week scatter plot, with the correlation
> - **Note:** missing values found and why they exist; the junk rows you removed
> - **Note:** the leakage columns and why they can't be features
>
> *Poster use: "Data" section and your first figure.*

---

## Phase 2: Feature engineering (Weeks 3-4 · Oct 26-Nov 8)

**Partner A** builds every feature in `src/features/build_features.py`. **Every feature uses previous weeks only.**
- [x] History: PPR points, last-3-week average and season-to-date average
- [x] Usage: targets, receptions, carries, target share, rush share, snap %
- [x] Opportunity: air yards share, WOPR
- [x] Efficiency: catch rate, yards per catch, yards per carry, QB EPA per attempt
- [ ] Opponent: PPR points and yards allowed to each position (season to date, before this week)
- [x] Game context: home/away, rest days, game total, implied team total (from schedules)
- [x] Team: team pass attempts per game
- [x] Save the final table to `data/processed/features.parquet` (Parquet instead of CSV: faster, keeps column types)

**Partner B**
- [x] Write a **leakage test**: for a few players, check by hand that each feature only uses earlier weeks
- [x] Decide how to handle early-season weeks with little history (e.g. drop weeks 1-2, or fill with last season's averages); record it in `docs/DECISIONS.md`
- [x] Set up the train/test split: **train 2020-2024, test 2025, live 2026**. Never a random split.

> 🔬 **Research checkpoint 2: Features**
> - **Table:** every feature, its group, its formula, and which positions use it (this becomes a poster table)
> - **Figure:** correlation of each feature with next week's points, by position
> - **Decision log:** how you handled leakage, early weeks, and missing snap counts
> - **Log entry:** which features you expect to matter most (compare later with the results)
>
> *Poster use: "Methods" section and the feature table.*

---

## Phase 3: Baselines & first models (Weeks 5-6 · Nov 9-22)

**Partner B**
- [x] Baseline 1: **last week's points**
- [x] Baseline 2: **last-3-week average**
- [x] Model 1: linear regression
- [x] Model 2: random forest or gradient boosting (e.g. `HistGradientBoostingRegressor`)
- [x] Score all four on the 2025 test season with **MAE** (average points missed), by position
- [x] Save the results to `reports/tables/model_comparison.csv`

**Partner A**
- [ ] Fix any data problems Partner B finds
- [x] Build the weekly pipeline script `src/pipeline/weekly_update.py`: download newest data, rebuild features, ready for predictions · one command: `python -m src.pipeline.weekly_update`
- [ ] ~~Add the FLEX ranking: combine RB, WR and TE predictions, sorted by predicted points~~ · **skipped:** the weekly prediction file is already sorted by projected points, so managers can fill a FLEX slot directly

> 🔬 **Research checkpoint 3: Does ML beat the baseline?** *(the core result)*
> - **Table:** MAE of every model and baseline, by position. **This is the main table on your poster.**
> - **Figure:** bar chart of MAE by position, baseline vs best model
> - **Note:** how much better (or worse) the model is, in points and in percent
> - **Log entry:** surprises; if the model *didn't* beat the baseline, write down why you think so (that's a valid finding)
>
> *Poster use: "Results" section.*

**Gate:** the best model beats the last-3-week baseline on 2025 before you go live. If not, spend one more week on features.

---

## Phase 4: Live predictions (Nov 23-Dec 1 for the submission · live demo at the gala)

Week 12 is the only week scored before the Dec 3 deadline. Keep predicting each upcoming week through the gala for the live demo.

**Partner A (Monday night / Tuesday)**
- [x] Run the weekly pipeline after Monday Night Football · weeks 12-13 made in notebooks 04-05; the script reproduces week 13 exactly (checked Dec 2); use the script from week 14 on
- [x] Commit the week's predictions to `predictions/2026/week_XX.csv` **before Thursday's game** (the commit timestamp proves you predicted in advance) · week 12 committed Nov 25, 7:46 pm ET; week 13 committed Dec 1, 11:03 pm ET

**Partner B (after the games)**
- [x] Score last week's predictions: MAE by position, model vs baseline · week 12 (`notebooks/08_live_scoring.ipynb`)
- [x] Add the week to `reports/tables/live_season_record.csv`
- [x] Note the 3 biggest misses and why they happened (injury? touchdown spike? blowout?) · week 12: all three were TD spikes

> 🔬 **Research checkpoint 4: Live record** *(week 12 by Tue Dec 1)*
> - One research log line: week, model MAE, baseline MAE, biggest miss and its cause
> - **Figure:** week 12 MAE by position, model vs baseline (bar chart). Say plainly that one week is a small sample; 2025 stays the headline
>
> *Poster use: "real-world test" figure. At the gala: live demo of predictions for the upcoming games.*

---

## Phase 5: Analysis & improvement (Nov 26-29 · model frozen Sun Nov 29)

**Partner B**
- [x] Feature importance for the best model, by position (permutation importance or SHAP)
- [x] Error analysis: where is the model worst? By position, by week of season, by player type
- [x] Try one improvement and measure it: tune the model, or remove useless features · median linear regression (aims at MAE) beat mean linear and tuned-loss boosting on 2024; dropping efficiency features did not help

**Partner A**
- [x] Add injury features: is a teammate at the same position out? How many targets/carries were "vacated"?
- [x] Test whether the injury features improve MAE (compare with and without) · no net gain on 2024 (WR slightly better, TE worse); not kept. Injury data used for the live Out filter

> 🔬 **Research checkpoint 5: What matters and where it fails**
> - **Figure:** top 10 features by importance, one panel per position
> - **Table:** with vs without injury features (MAE)
> - **Examples:** 2-3 specific players where the model was very right or very wrong, with the reason
> - **Log entry:** compare the important features with your Phase 0 hypothesis
>
> *Poster use: "Discussion" section and the feature-importance figure.*

---

## Phase 6 (optional stretch): Breakout detector

Only if Phases 3-5 are done by Sat Nov 28. Otherwise, list it as a future direction on the poster.

**Partner A**
- [ ] Define a breakout (e.g. 15+ PPR points from a player averaging under 8) and label past weeks
- [ ] Add Sleeper API trending adds as a feature

**Partner B**
- [ ] Train a classifier (logistic regression, then gradient boosting); score precision and recall
- [ ] Track flagged players during the live season

> 🔬 **Research checkpoint 6:** precision of flagged breakouts, and a list of real hits and misses.

---

## Phase 7: Final results & poster (Nov 29-Dec 3 · everything due Thu Dec 3)

**Both**
- [x] Freeze the model (Sun Nov 29); rescore 2025 once with the final version; add the week 12 live results (Tue Dec 1) · median linear regression on v2; 2025 real-role −10.3%; week 12 live −7.5%
- [ ] Fill every row of `docs/POSTER_EVIDENCE.md`
- [ ] Draft the poster together; each partner writes their own sections first
- [ ] Have someone outside the project read the poster and ask questions

**Partner A**
- [x] Clean up `src/` and the data pipeline so anyone can rerun it · `src/` mirrors notebooks 01, 02, 04 and 05 (final model + Out filter)
- [ ] Write the Data and Methods sections of the poster

**Partner B**
- [ ] Make final, poster-quality versions of all figures (large fonts, consistent colors)
- [ ] Write the Results, Discussion and Limitations sections

> 🔬 **Research checkpoint 7: The story**
> - Write a 3-sentence summary: question, method, main result with its number
> - List 3 limitations and 3 future directions
> - Update the README with the final results and figures

---

## Phase 8: Research gala prep (Dec 4-10 · gala Fri Dec 11)

- [ ] Write a 60-second pitch and a 3-minute walkthrough of the poster; practice both
- [ ] Prepare answers to likely questions: *How do you know you didn't cheat (leakage)? Why not just use ESPN's projections? What would you do with more time?*
- [ ] Put a QR code on the poster linking to the GitHub repo
- [ ] Live demo: a laptop or tablet showing predictions for the upcoming week's games (commit week 14 predictions before Thu Dec 10)

---

## Weekly routine (both partners, every week)

1. Work on your tasks; commit with clear messages (`Add opponent points-allowed feature`)
2. Write a research log entry before you close the laptop (5 minutes, template in `docs/RESEARCH_LOG.md`)
3. Save any figure or table you might want later to `reports/`, even rough ones
4. 30-minute sync: show each other what you did, update checkboxes, plan next week

---

## Repo structure

```
fantasy-football-ml/
├── README.md                  # project summary, results, how to run
├── ROADMAP.md                 # this file
├── requirements.txt           # Python packages for the notebooks
├── docs/
│   ├── RESEARCH_LOG.md        # dated entries, both partners
│   ├── DECISIONS.md           # every important choice and why
│   └── POSTER_EVIDENCE.md     # checklist mapping poster sections to saved evidence
├── data/
│   ├── raw/                   # downloaded files (gitignored)
│   ├── processed/             # cleaned tables and features
│   └── DATA_DICTIONARY.md
├── notebooks/
│   ├── 01_load_data.ipynb
│   ├── 02_clean_data.ipynb
│   ├── 03_exploration.ipynb
│   ├── 04_features.ipynb
│   ├── 05_baselines_models.ipynb
│   ├── 06_feature_importance.ipynb
│   ├── 07_error_analysis.ipynb
│   ├── 08_live_scoring.ipynb
│   └── 09_poster_figures.ipynb
├── src/                       # run: python -m src.pipeline.weekly_update
│   ├── features/build_features.py
│   ├── models/train.py
│   └── pipeline/weekly_update.py
├── predictions/2026/          # week_XX.csv, committed before games
└── reports/
    ├── figures/
    └── tables/
```
