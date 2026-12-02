"""Train the final model and predict the upcoming week (same logic as notebooks/05_baselines_models.ipynb)."""

import pandas as pd                                                       # tables
from sklearn.impute import SimpleImputer                                  # fills blanks
from sklearn.linear_model import QuantileRegressor                        # median linear regression
from sklearn.pipeline import make_pipeline                                # blank-filling -> model

from src.features.build_features import FEATURES_V2, TARGET               # the feature list and target

POSITIONS = ["QB", "RB", "WR", "TE"]                                      # one model per position
ROLE_CUTOFF = 0.25                                                        # real-role threshold (Decision 3)


def make_model():                                                         # the frozen final model
    return make_pipeline(SimpleImputer(strategy="median", add_indicator=True),       # median fill + "was missing" flags
                         QuantileRegressor(quantile=0.5, alpha=0, solver="highs"))   # predicts the median


def train_and_predict(features):                                          # train on played games, predict upcoming ones
    df = features[features["history_flag"] == "ok"]                       # rows with history (Decision 2)
    played = df[df["is_upcoming"] == 0]                                   # every game already played
    upcoming = df[df["is_upcoming"] == 1]                                 # next week's games
    parts = []                                                            # one prediction table per position
    for pos in POSITIONS:                                                 # one model per position
        tr = played[played["position"] == pos]                           # training rows
        up = upcoming[(upcoming["position"] == pos) &                     # upcoming rows...
                      (upcoming["self_out"] == 0)]                        # ...minus players ruled Out
        cols = [c for c in FEATURES_V2 if tr[c].notna().any()]            # skip all-blank features for this position
        model = make_model().fit(tr[cols], tr[TARGET])                    # train
        out = up[["player_id", "player_display_name", "position", "team",   # who and which game
                  "opponent_team", "season", "week", "history_flag"]].copy()
        out["pred_model"] = model.predict(up[cols])                       # our prediction
        out["pred_baseline2"] = up["fantasy_points_ppr_last3"]            # Baseline 2 (for scoring later)
        out["real_role"] = up["offense_pct_last3"] >= ROLE_CUTOFF         # headline group flag
        parts.append(out)                                                 # keep this position
    return pd.concat(parts).sort_values("pred_model", ascending=False)    # all positions, best projection first