"""Train the final model and predict the upcoming week (same logic as notebooks/05_baselines_models.ipynb)."""

import pandas as pd                                                       # tables
from sklearn.impute import SimpleImputer
from sklearn.linear_model import QuantileRegressor
from sklearn.pipeline import make_pipeline

from src.features.build_features import FEATURES_V2, TARGET               # the feature list and target

POSITIONS = ["QB", "RB", "WR", "TE"]
ROLE_CUTOFF = 0.25                                                        # real-role threshold (Decision 3)


def make_model():                                                         # the frozen final model
    return make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                         QuantileRegressor(quantile=0.5, alpha=0, solver="highs"))


def train_and_predict(features):                                          # train on played games, predict upcoming ones
    df = features[features["history_flag"] == "ok"]                       # rows with history (Decision 2)
    played = df[df["is_upcoming"] == 0]
    upcoming = df[df["is_upcoming"] == 1]
    parts = []
    for pos in POSITIONS:
        tr = played[played["position"] == pos]
        up = upcoming[(upcoming["position"] == pos) &
                      (upcoming["self_out"] == 0)]                        # skip players ruled Out
        cols = [c for c in FEATURES_V2 if tr[c].notna().any()]
        model = make_model().fit(tr[cols], tr[TARGET])
        out = up[["player_id", "player_display_name", "position", "team",
                  "opponent_team", "season", "week", "history_flag"]].copy()
        out["pred_model"] = model.predict(up[cols])
        out["pred_baseline2"] = up["fantasy_points_ppr_last3"]
        out["real_role"] = up["offense_pct_last3"] >= ROLE_CUTOFF
        parts.append(out)
    return pd.concat(parts).sort_values("pred_model", ascending=False)