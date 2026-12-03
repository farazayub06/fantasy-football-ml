"""Export the small files the Streamlit app reads (app/data/), from the local data files.

Run from the repo root:   python -m src.pipeline.export_app_data
(weekly_update.py also runs this automatically at the end.)
"""

from pathlib import Path                                                  # file paths

import pandas as pd                                                       # tables

ROOT = Path(__file__).resolve().parents[2]                                # repo root (this file is src/pipeline/...)
RAW, PROCESSED = ROOT / "data" / "raw", ROOT / "data" / "processed"       # local data folders (not in Git)
APP_DATA = ROOT / "app" / "data"                                          # small exports the app reads (committed)


def export_app_data(season=2026):                                         # write the 2 app files for one season
    clean = pd.read_parquet(PROCESSED / "player_weeks_clean.parquet")     # cleaned player-games (notebook 02 / weekly_update)
    s = clean[clean["season"] == season].sort_values(["player_id", "week"])  # this season only, in order

    games = s[["player_id", "player_display_name", "position", "team",    # who
               "opponent_team", "week", "fantasy_points_ppr", "offense_pct"]]  # when, actual points, snap share
    APP_DATA.mkdir(parents=True, exist_ok=True)                           # create app/data if missing
    games.round(3).to_csv(APP_DATA / f"season_{season}_games.csv", index=False)  # actual scores per player-week

    cols = ["player_id", "player_display_name", "position", "team"]       # basic player info
    if "headshot_url" in s.columns:                                       # nflverse photo link, if the stats have it
        cols.append("headshot_url")
    players = s.groupby("player_id").tail(1)[cols].copy()                 # most recent game -> current team and photo
    if "headshot_url" not in players.columns:                             # no photo column -> blank (app shows initials)
        players["headshot_url"] = ""

    inj_path = RAW / "injuries_2020_2026.parquet"                         # injury reports (optional)
    players["injury_status"], players["injury_week"] = "", pd.NA          # default: no designation
    if inj_path.exists():
        inj = pd.read_parquet(inj_path)                                   # all reports
        inj = inj[(inj["season"] == season) & (inj["game_type"] == "REG")].copy()  # this season, regular season
        inj["week"] = inj["week"].astype(int)                             # 13.0 -> 13
        latest_week = inj["week"].max()                                   # newest report week
        inj = (inj[inj["week"] == latest_week]                            # only the newest week's reports
                 .sort_values("date_modified")
                 .drop_duplicates("gsis_id", keep="last"))                # each player's final report
        status = inj[["gsis_id", "report_status", "week"]].rename(       # rename to our column names
            columns={"gsis_id": "player_id", "report_status": "injury_status_new", "week": "injury_week_new"})
        players = players.merge(status, on="player_id", how="left")       # attach to players
        players["injury_status"] = players["injury_status_new"].fillna("")  # blank = no designation
        players["injury_week"] = players["injury_week_new"]               # week of that report
        players = players.drop(columns=["injury_status_new", "injury_week_new"])  # remove helpers
    players.to_csv(APP_DATA / f"players_{season}.csv", index=False)       # player info for the app
    print(f"App data: {len(games):,} games, {len(players):,} players -> {APP_DATA}")  # confirm


if __name__ == "__main__":                                                # only when run as a script
    export_app_data()                                                     # go