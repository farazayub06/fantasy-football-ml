# Poster Evidence Tracker

Every section of the final poster and the evidence it needs. Fill in the file path when an item is saved, so poster week is assembly, not scrambling. Checkpoint numbers match `ROADMAP.md`.

## Title & research question
| Item | Checkpoint | Owner | Saved at | Done |
|---|---|---|---|---|
| One-sentence research question | 0 | Both | `docs/RESEARCH_LOG.md` (Research questions) | [x] |
| Starting hypothesis | 0 | Both | `docs/RESEARCH_LOG.md` (Starting hypothesis, H1-H4) | [x] |
| 3-sentence summary (question, method, result with its number) | 7 | Both | | [ ] |

## Data
| Item | Checkpoint | Owner | Saved at | Done |
|---|---|---|---|---|
| Data sources (nflverse player stats, schedules, snap counts) | 1 | A | `data/DATA_DICTIONARY.md` (sections 1-2) | [x] |
| Table: seasons, rows, players, columns after cleaning | 1 | A | `reports/tables/data_summary.csv` (`notebooks/09_poster_figures.ipynb`) | [x] |
| Figure: PPR points distribution by position | 1 | B | `reports/figures/ppr_by_position.png` | [x] |
| Figure: last week vs this week scatter + correlation | 1 | B | `reports/figures/last_week_scatter.png` (`notebooks/09_poster_figures.ipynb`) | [x] |
| Data issues found (missing values, junk rows) | 1 | A | `docs/RESEARCH_LOG.md` (2026-10-15, 2026-10-29 entries); `docs/DECISIONS.md` (missing snap counts) | [x] |

## Methods
| Item | Checkpoint | Owner | Saved at | Done |
|---|---|---|---|---|
| Table: features, groups, formulas, positions | 2 | A | `data/DATA_DICTIONARY.md` (section 3, Features) | [x] |
| Pipeline diagram (data → features → model → weekly predictions) | 2 | A | `reports/figures/pipeline_diagram.png` (`notebooks/09_poster_figures.ipynb`) | [x] |
| How leakage was prevented | 2 | B | `docs/RESEARCH_LOG.md` (leakage columns + Jefferson check); `data/DATA_DICTIONARY.md` (section 5) | [x] |
| Train/test/live split (2020-24 / 2025 / 2026) | 2 | B | `docs/DECISIONS.md` (2026-11-19 Train/test split) | [x] |
| Models and baselines used | 3 | B | `notebooks/05_baselines_models.ipynb`; `docs/DECISIONS.md` (2026-11-29 Final model: median linear regression); model choice on 2024: `reports/tables/model_choice_2024.csv` | [x] |

## Results
| Item | Checkpoint | Owner | Saved at | Done |
|---|---|---|---|---|
| **Main table: MAE by model and position** | 3 | B | `reports/tables/model_comparison_wide.csv` (final model = median linear regression; updated 2026-11-29), long form `model_comparison.csv` | [x] |
| Figure: MAE by position, baseline vs best model | 3 | B | `reports/figures/mae_by_position.png` (median model, updated 2026-11-29) | [x] |
| Figure: live 2026 MAE, model vs baseline | 4 | B | `reports/figures/live_week12.png` (week 12; data `reports/tables/live_season_record.csv`, `notebooks/08_live_scoring.ipynb`) | [x] |
| Figure: top features by position | 5 | B | `reports/figures/feature_importance_top10.png` (final median model; QB panel labeled as an artifact, see DECISIONS 2026-12-02; data: `reports/tables/feature_importance.csv`, `group_importance.csv`) | [x] |
| Table: with vs without injury features | 5 | A | `reports/tables/v3_ablation_2024.csv` (2024 check: no net gain) | [x] |
| Table: model vs Sleeper projections vs Vegas-tilted baseline (RQ4) | 5 | B | `reports/tables/market_baseline_2025.csv` (end of `notebooks/07_error_analysis.ipynb`; download in `notebooks/10_market_baseline.ipynb`); model 4.98 vs Sleeper 5.00; bootstrap: tie at every position (`market_baseline_bootstrap_2025.csv`) | [x] |
| *(Stretch)* Breakout detector precision | 6 | Both | | [ ] |

## Discussion & limitations
| Item | Checkpoint | Owner | Saved at | Done |
|---|---|---|---|---|
| Hypothesis vs actual results | 5 | Both | `docs/RESEARCH_LOG.md` (H1: 2026-11-20 entry; H2, H3: 2026-11-26 entry; H4: 2026-11-27 entry) | [x] |
| 2-3 player examples (big hits and misses, with reasons) | 5 | B | `reports/tables/biggest_misses_2025.csv`, `best_predictions_2025.csv`; chosen examples in "Planned poster examples" below | [ ] |
| Where the model fails (error analysis) | 5 | B | `notebooks/07_error_analysis.ipynb`; final: `reports/tables/errors_by_*_2025.csv` (median model, 2025); decision run: `errors_by_*_2024.csv` | [x] |
| 3 limitations | 7 | Both | | [ ] |
| 3 future directions | 7 | Both | | [ ] |

## Gala extras
| Item | Owner | Done |
|---|---|---|
| QR code to the GitHub repo | A | [ ] |
| 60-second pitch, practiced | Both | [ ] |
| Answers to likely questions | Both | [ ] |
| Live demo (week 14 predictions at the gala) | A | [ ] |

---

## Planned poster examples (biggest misses)

**Use the 2025 examples** (headline season, final median model; `notebooks/07_error_analysis.ipynb` run with `EVAL_SEASON = 2025`, saved as `reports/tables/biggest_misses_2025.csv`). All 15 biggest 2025 misses were touchdown games, and all were large underpredictions, so the examples illustrate H4: TD spikes and sudden role changes are where the model fails. One example per type of failure:

| Player | Game | Predicted → actual | Type of miss |
|---|---|---|---|
| Jahmyr Gibbs (RB, DET) | 2025 week 12 vs NYG | 15.1 → 55.4 | **TD spike:** 3+ TDs with a normal role (snap % 63% → 74%) |
| Malik Willis (QB, GB) | 2025 week 17 vs BAL | 3.9 → 31.5 | **Backup forced to start:** snap % 29% → 83% |
| Rico Dowdle (RB, CAR) | 2025 week 5 vs MIA | 5.3 → 32.4 | **Role jump:** snap % 36% → 67% |
| Patrick Mahomes (QB, KC) | 2025 week 8 vs WAS | 22.0 → 23.0 | **Very right:** 3+ TD game predicted within 1 point, while the baseline (28.2) missed by 5.2 (`reports/tables/best_predictions_2025.csv`) |

**Key message for the Discussion section (2025, final model):** predicting the typical (median) game makes the model much better in normal weeks and slightly worse in touchdown weeks. In no-TD games (69% of real-role games) MAE is 3.58 vs the baseline's 4.57 (+21.6%); in 1, 2 and 3+ TD games the baseline is 3-6% better. Because most weeks are normal, the net result is −10.3%.

**Before the poster:**
- Check the injury news for the Willis and Dowdle weeks before stating a cause (the snap-% jumps suggest a teammate was out)
- Note for the caption: all 10 most accurate 20+ point predictions were QBs. For a starting QB, 20 points is a normal game; for RB/WR/TE it's a boom game. The model is accurate when a big game is the player's normal game

**Backup (2024 run, old mean-linear model, `reports/tables/biggest_misses_2024.csv`):** Jauan Jennings 2024 wk 3 (8.1 → 46.5; 3+ TDs, snap % 52% → 85%), Zach Charbonnet wk 14 (8.1 → 38.3; snap % 38% → 80%), Ja'Marr Chase wk 10 (17.2 → 55.4; 3+ TDs).
