"""Weekly pipeline: download -> clean -> features -> train -> save predictions/2026/week_XX.csv.

Run from the repo root:   python -m src.pipeline.weekly_update
Run on Tuesday/Wednesday, after Monday Night Football.
"""

import argparse                                                           # command-line options
from pathlib import Path

import numpy as np                                                        # math helpers
import pandas as pd

from src.features.build_features import build_features                    # feature step
from src.models.train import train_and_predict
from src.pipeline.export_app_data import export_app_data

ROOT = Path(__file__).resolve().parents[2]                                # repo root (this file is src/pipeline/...)
RAW, PROCESSED = ROOT / "data" / "raw", ROOT / "data" / "processed"
SEASONS = list(range(2020, 2027))
LIVE_SEASON = 2026


def download():                                                           # same as notebooks/01_load_data.ipynb
    import nflreadpy as nfl                                               # imported here so other steps don't need it
    RAW.mkdir(parents=True, exist_ok=True)
    nfl.load_player_stats(SEASONS, summary_level="week").to_pandas().to_parquet(RAW / "player_stats_week_2020_2026.parquet", index=False)
    nfl.load_schedules(SEASONS).to_pandas().to_parquet(RAW / "schedules_2020_2026.parquet", index=False)
    nfl.load_snap_counts(SEASONS).to_pandas().to_parquet(RAW / "snap_counts_2020_2026.parquet", index=False)
    ids = nfl.load_players().to_pandas()[["gsis_id", "pfr_id"]].dropna()
    ids.to_parquet(RAW / "player_ids.parquet", index=False)
    nfl.load_injuries(SEASONS).to_pandas().to_parquet(RAW / "injuries_2020_2026.parquet", index=False)


def clean():                                                              # same as notebooks/02_clean_data.ipynb
    stats = pd.read_parquet(RAW / "player_stats_week_2020_2026.parquet")
    schedules = pd.read_parquet(RAW / "schedules_2020_2026.parquet")
    snaps = pd.read_parquet(RAW / "snap_counts_2020_2026.parquet")
    ids = pd.read_parquet(RAW / "player_ids.parquet")

    stats = stats[stats["position"].isin(["QB", "RB", "WR", "TE"]) &      # fantasy positions...
                  (stats["season_type"] == "REG") &
                  stats["player_id"].notna()]

    snaps = snaps[snaps["game_type"] == "REG"]                            # regular season snaps
    snaps = snaps.merge(ids.drop_duplicates("pfr_id"),                    # PFR ID -> GSIS ID
                        left_on="pfr_player_id", right_on="pfr_id", how="left")
    snaps = (snaps[["gsis_id", "season", "week", "offense_snaps", "offense_pct"]]
               .rename(columns={"gsis_id": "player_id"})
               .dropna(subset=["player_id"])
               .drop_duplicates(["player_id", "season", "week"]))
    stats = stats.merge(snaps, on=["player_id", "season", "week"], how="left", validate="many_to_one")

    games = schedules[["game_id", "home_team", "away_team", "total_line", "spread_line", "home_rest", "away_rest"]]
    stats = stats.merge(games, on="game_id", how="left", validate="many_to_one")   # attach game info
    home = stats["team"] == stats["home_team"]                            # player's team is home?
    stats["is_home"] = home.astype(int)
    stats["rest_days"] = np.where(home, stats["home_rest"], stats["away_rest"])
    stats["implied_total"] = np.where(home, (stats["total_line"] + stats["spread_line"]) / 2,
                                      (stats["total_line"] - stats["spread_line"]) / 2)
    stats = stats.reset_index(drop=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    stats.to_parquet(PROCESSED / "player_weeks_clean.parquet", index=False)
    return stats, schedules


def main():                                                               # run the whole pipeline
    parser = argparse.ArgumentParser(description="Weekly fantasy predictions")
    parser.add_argument("--skip-download", action="store_true",
                        help="use the raw files already in data/raw")
    parser.add_argument("--out", default=None,
                        help="output CSV path (default predictions/2026/week_XX.csv)")
    args = parser.parse_args()

    if not args.skip_download:                                            # normal weekly run
        print("Downloading data...")
        download()
    stats, schedules = clean()
    injuries = pd.read_parquet(RAW / "injuries_2020_2026.parquet")        # injury reports
    features, week = build_features(stats, schedules, injuries, LIVE_SEASON)
    features.to_parquet(PROCESSED / "features.parquet", index=False)
    print(f"Predicting week {week}")
    preds = train_and_predict(features)

    path = Path(args.out) if args.out else ROOT / "predictions" / str(LIVE_SEASON) / f"week_{week:02d}.csv"  # where to save
    if path.exists():                                                     # advance predictions are final
        print(f"{path} already exists. NOT overwriting.")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        preds.round(2).to_csv(path, index=False)
        print(f"Saved {len(preds)} predictions to {path}")
    print(preds.head(10).round(1).to_string(index=False))

    export_app_data(LIVE_SEASON)                                          # refresh the app's season scores, photos, injuries
    print("Now commit predictions/ and app/data/ so the website updates")


if __name__ == "__main__":                                                # only when run as a script
    main()