"""Weekly pipeline: download -> clean -> features -> train -> save predictions/2026/week_XX.csv.

Run from the repo root:   python -m src.pipeline.weekly_update
Run on Tuesday/Wednesday, after Monday Night Football.
"""

import argparse                                                           # command-line options
from pathlib import Path                                                  # file paths

import numpy as np                                                        # math helpers
import pandas as pd                                                       # tables

from src.features.build_features import build_features                    # feature step
from src.models.train import train_and_predict                            # model step
from src.pipeline.export_app_data import export_app_data                 # app data step

ROOT = Path(__file__).resolve().parents[2]                                # repo root (this file is src/pipeline/...)
RAW, PROCESSED = ROOT / "data" / "raw", ROOT / "data" / "processed"       # data folders
SEASONS = list(range(2020, 2027))                                         # 2020 through 2026
LIVE_SEASON = 2026                                                        # the season being predicted


def download():                                                           # same as notebooks/01_load_data.ipynb
    import nflreadpy as nfl                                               # imported here so other steps don't need it
    RAW.mkdir(parents=True, exist_ok=True)                                # create data/raw if missing
    nfl.load_player_stats(SEASONS, summary_level="week").to_pandas().to_parquet(RAW / "player_stats_week_2020_2026.parquet", index=False)  # weekly stats
    nfl.load_schedules(SEASONS).to_pandas().to_parquet(RAW / "schedules_2020_2026.parquet", index=False)        # games + Vegas lines
    nfl.load_snap_counts(SEASONS).to_pandas().to_parquet(RAW / "snap_counts_2020_2026.parquet", index=False)   # snap counts
    ids = nfl.load_players().to_pandas()[["gsis_id", "pfr_id"]].dropna()  # GSIS <-> PFR translator
    ids.to_parquet(RAW / "player_ids.parquet", index=False)               # save it
    nfl.load_injuries(SEASONS).to_pandas().to_parquet(RAW / "injuries_2020_2026.parquet", index=False)         # injury reports


def clean():                                                              # same as notebooks/02_clean_data.ipynb
    stats = pd.read_parquet(RAW / "player_stats_week_2020_2026.parquet")  # raw weekly stats
    schedules = pd.read_parquet(RAW / "schedules_2020_2026.parquet")      # raw schedules
    snaps = pd.read_parquet(RAW / "snap_counts_2020_2026.parquet")        # raw snap counts
    ids = pd.read_parquet(RAW / "player_ids.parquet")                     # ID translator

    stats = stats[stats["position"].isin(["QB", "RB", "WR", "TE"]) &      # fantasy positions...
                  (stats["season_type"] == "REG") &                       # ...regular season...
                  stats["player_id"].notna()]                             # ...no blank junk rows

    snaps = snaps[snaps["game_type"] == "REG"]                            # regular season snaps
    snaps = snaps.merge(ids.drop_duplicates("pfr_id"),                    # PFR ID -> GSIS ID
                        left_on="pfr_player_id", right_on="pfr_id", how="left")
    snaps = (snaps[["gsis_id", "season", "week", "offense_snaps", "offense_pct"]]   # keep what we need
               .rename(columns={"gsis_id": "player_id"})                  # same name as stats
               .dropna(subset=["player_id"])                              # no GSIS match -> drop
               .drop_duplicates(["player_id", "season", "week"]))         # one row per player-week
    stats = stats.merge(snaps, on=["player_id", "season", "week"], how="left", validate="many_to_one")  # attach snaps

    games = schedules[["game_id", "home_team", "away_team", "total_line", "spread_line", "home_rest", "away_rest"]]
    stats = stats.merge(games, on="game_id", how="left", validate="many_to_one")   # attach game info
    home = stats["team"] == stats["home_team"]                            # player's team is home?
    stats["is_home"] = home.astype(int)                                   # 1 = home, 0 = away
    stats["rest_days"] = np.where(home, stats["home_rest"], stats["away_rest"])     # his team's rest days
    stats["implied_total"] = np.where(home, (stats["total_line"] + stats["spread_line"]) / 2,   # home expected points
                                      (stats["total_line"] - stats["spread_line"]) / 2)         # away expected points
    stats = stats.reset_index(drop=True)                                  # tidy row numbers
    PROCESSED.mkdir(parents=True, exist_ok=True)                          # create data/processed if missing
    stats.to_parquet(PROCESSED / "player_weeks_clean.parquet", index=False)  # same file notebook 02 saves
    return stats, schedules                                               # hand both to the next step


def main():                                                               # run the whole pipeline
    parser = argparse.ArgumentParser(description="Weekly fantasy predictions")  # command-line options:
    parser.add_argument("--skip-download", action="store_true",           #   reuse data/raw instead of downloading
                        help="use the raw files already in data/raw")
    parser.add_argument("--out", default=None,                            #   save somewhere else (e.g. for a check)
                        help="output CSV path (default predictions/2026/week_XX.csv)")
    args = parser.parse_args()                                            # read the options

    if not args.skip_download:                                            # normal weekly run
        print("Downloading data...")                                      # progress message
        download()                                                        # step 1
    stats, schedules = clean()                                            # step 2
    injuries = pd.read_parquet(RAW / "injuries_2020_2026.parquet")        # injury reports
    features, week = build_features(stats, schedules, injuries, LIVE_SEASON)  # step 3
    features.to_parquet(PROCESSED / "features.parquet", index=False)      # same file notebook 04 saves
    print(f"Predicting week {week}")                                      # always check this
    preds = train_and_predict(features)                                   # step 4

    path = Path(args.out) if args.out else ROOT / "predictions" / str(LIVE_SEASON) / f"week_{week:02d}.csv"  # where to save
    if path.exists():                                                     # advance predictions are final
        print(f"{path} already exists. NOT overwriting.")                 # protect committed files
    else:                                                                 # first time for this week
        path.parent.mkdir(parents=True, exist_ok=True)                    # create the folder if missing
        preds.round(2).to_csv(path, index=False)                          # save
        print(f"Saved {len(preds)} predictions to {path}")               # confirm
    print(preds.head(10).round(1).to_string(index=False))                 # top 10 projections

    export_app_data(LIVE_SEASON)                                          # refresh the app's season scores, photos, injuries
    print("Now commit predictions/ and app/data/ so the website updates")  # reminder


if __name__ == "__main__":                                                # only when run as a script
    main()                                                                # go