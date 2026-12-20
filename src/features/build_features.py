"""Build model features from the cleaned player-game table (same logic as notebooks/04_features.ipynb)."""

import numpy as np                                                        # math helpers
import pandas as pd

ID_COLS = ["player_id", "player_display_name", "position", "team", "opponent_team",
           "season", "week", "history_flag", "is_upcoming", "self_out"]              # when + row labels (never model inputs)

FEATURES_V2 = [                                                           # the 26 features the final model uses
    "fantasy_points_ppr_last1", "fantasy_points_ppr_last3", "fantasy_points_ppr_season",       # history
    "targets_last3", "receptions_last3", "carries_last3", "offense_pct_last3",
    "target_share_last3", "air_yards_share_last3", "wopr_last3", "carry_share_last3",
    "attempts_last3", "passing_yards_last3", "passing_tds_last3",
    "passing_interceptions_last3", "epa_per_att_last3", "rushing_yards_last3",
    "catch_rate_last3", "yards_per_catch_last3", "yards_per_carry_last3",
    "team_att_avg", "opp_ppr_allowed_avg",
    "implied_total", "total_line", "is_home", "rest_days",
]

CANDIDATE_COLS = ["teammates_out", "vacated_tgt_share",                   # injury features tested on 2024 (not used by the model)
                  "vacated_car_share", "starting_qb_out"]

TARGET = "fantasy_points_ppr"                                             # what the model predicts


def next_week(schedules, season):                                         # which week to predict
    unplayed = schedules[(schedules["season"] == season) &
                         (schedules["game_type"] == "REG") &
                         (schedules["home_score"].isna())]
    return int(unplayed["week"].min())


def add_upcoming_rows(df, schedules, season, week):                       # placeholder rows for next week's games
    games = schedules[(schedules["season"] == season) &                   # this season...
                      (schedules["week"] == week) &
                      (schedules["game_type"] == "REG")]
    home_side = games.assign(team=games["home_team"], opponent_team=games["away_team"],
                             is_home=1, rest_days=games["home_rest"])
    away_side = games.assign(team=games["away_team"], opponent_team=games["home_team"],
                             is_home=0, rest_days=games["away_rest"])
    sides = pd.concat([home_side, away_side])
    sides["implied_total"] = np.where(sides["is_home"] == 1,
                                      (sides["total_line"] + sides["spread_line"]) / 2,
                                      (sides["total_line"] - sides["spread_line"]) / 2)
    recent = df[(df["season"] == season) & (df["week"] >= week - 3)]
    latest = (recent.sort_values("week").groupby("player_id").tail(1)
              [["player_id", "player_display_name", "position", "team"]])
    upcoming = latest.merge(
        sides[["game_id", "team", "opponent_team", "home_team", "away_team",
               "total_line", "spread_line", "home_rest", "away_rest",
               "is_home", "rest_days", "implied_total"]],
        on="team", how="inner")
    upcoming["season"], upcoming["week"] = season, week
    upcoming["is_upcoming"] = 1                                           # not played yet
    df = df.copy()                                                        # don't change the caller's table
    df["is_upcoming"] = 0
    return (pd.concat([df, upcoming], ignore_index=True)
              .sort_values(["player_id", "season", "week"])
              .reset_index(drop=True))


def add_rolling_features(df):                                             # history, usage, passing, efficiency, role
    g = df.groupby(["player_id", "season"])
    last3 = lambda s: s.shift(1).rolling(3, min_periods=1).mean()
    sum3 = lambda s: s.shift(1).rolling(3, min_periods=1).sum()
    for c in ["fantasy_points_ppr", "targets", "receptions", "carries", "offense_pct",
              "attempts", "passing_yards", "passing_tds", "passing_interceptions", "rushing_yards"]:
        df[f"{c}_last3"] = g[c].transform(last3)

    epa_sum, att_sum = g["passing_epa"].transform(sum3), g["attempts"].transform(sum3)  # EPA and attempts, last 3 games
    df["epa_per_att_last3"] = epa_sum / att_sum
    df.loc[att_sum < 20, "epa_per_att_last3"] = np.nan

    df["fantasy_points_ppr_last1"] = g["fantasy_points_ppr"].shift(1)    # last game's points
    df["fantasy_points_ppr_season"] = g["fantasy_points_ppr"].transform(
        lambda s: s.shift(1).expanding().mean())

    rec, tgt = g["receptions"].transform(sum3), g["targets"].transform(sum3)          # catches, targets (last 3)
    rec_yds = g["receiving_yards"].transform(sum3)
    car, rush_yds = g["carries"].transform(sum3), g["rushing_yards"].transform(sum3)
    df["catch_rate_last3"] = rec / tgt                                    # catches per target
    df["yards_per_catch_last3"] = rec_yds / rec
    df["yards_per_carry_last3"] = rush_yds / car
    eff = ["catch_rate_last3", "yards_per_catch_last3", "yards_per_carry_last3"]
    df[eff] = df[eff].replace([np.inf, -np.inf], np.nan)

    df["team_carries"] = df.groupby(["team", "season", "week"])["carries"].transform("sum")
    df["carry_share"] = df["carries"] / df["team_carries"]
    g = df.groupby(["player_id", "season"])                               # regroup so it sees carry_share
    for c in ["target_share", "air_yards_share", "wopr", "carry_share"]:
        df[f"{c}_last3"] = g[c].transform(last3)
    return df


def add_injury_columns(df, injuries):                                     # self_out (live filter) + tested candidates
    inj = injuries[(injuries["game_type"] == "REG") &
                   (injuries["position"].isin(["QB", "RB", "WR", "TE"]))].copy()
    inj["season"] = inj["season"].astype(int)
    inj["week"] = inj["week"].astype(int)
    inj = (inj.sort_values("date_modified")
              .drop_duplicates(["gsis_id", "season", "week"], keep="last"))
    out = (inj[inj["report_status"] == "Out"]                             # players ruled Out before the game
             [["gsis_id", "season", "week", "team", "position"]]
             .rename(columns={"gsis_id": "player_id"}))

    g = df.groupby(["player_id", "season"])
    thru = lambda s: s.rolling(3, min_periods=1).mean()
    df["tgt_thru"] = g["target_share"].transform(thru)                    # recent target share
    df["car_thru"] = g["carry_share"].transform(thru)
    df["att_thru"] = g["attempts"].transform(thru)
    hist = (df[df["is_upcoming"] == 0]
              [["player_id", "season", "week", "tgt_thru", "car_thru", "att_thru"]]
              .sort_values("week"))
    out = pd.merge_asof(out.sort_values("week"), hist,                    # each Out player's most recent game...
                        on="week", by=["player_id", "season"],
                        allow_exact_matches=False)
    out["vac_tgt"] = out["tgt_thru"].fillna(0)
    out["vac_car"] = out["car_thru"].fillna(0)

    team_out = (out.groupby(["team", "season", "week", "position"])
                   .agg(teammates_out=("player_id", "size"),              #   players Out
                        vacated_tgt_share=("vac_tgt", "sum"),             #   target share left behind
                        vacated_car_share=("vac_car", "sum"))
                   .reset_index())
    df = df.merge(team_out, on=["team", "season", "week", "position"], how="left", validate="many_to_one")
    new = ["teammates_out", "vacated_tgt_share", "vacated_car_share"]
    df[new] = df[new].fillna(0)

    qb_out = (out[(out["position"] == "QB") & (out["att_thru"] >= 20)]    # Out QBs who were starting (20+ attempts)
                [["team", "season", "week"]].drop_duplicates())
    qb_out["starting_qb_out"] = 1
    df = df.merge(qb_out, on=["team", "season", "week"], how="left", validate="many_to_one")
    df["starting_qb_out"] = df["starting_qb_out"].fillna(0).astype(int)

    own = (out[["player_id", "season", "week", "vac_tgt", "vac_car"]]     # the player's OWN Out status
             .rename(columns={"vac_tgt": "own_tgt", "vac_car": "own_car"}))
    own["self_out"] = 1                                                   # flag: he is ruled Out
    df = df.merge(own, on=["player_id", "season", "week"], how="left", validate="many_to_one")
    df["self_out"] = df["self_out"].fillna(0).astype(int)
    df["teammates_out"] -= df["self_out"]
    df["vacated_tgt_share"] -= df["own_tgt"].fillna(0)
    df["vacated_car_share"] -= df["own_car"].fillna(0)
    return df.drop(columns=["own_tgt", "own_car", "tgt_thru", "car_thru", "att_thru"])


def add_team_and_opponent(df):                                            # opponent PPR allowed + team pass attempts
    allowed = (df.groupby(["opponent_team", "season", "week", "position"])[TARGET]  # points each defense allowed
                 .sum().reset_index(name="ppr_allowed"))
    allowed = allowed.sort_values(["opponent_team", "position", "season", "week"])
    allowed["opp_ppr_allowed_avg"] = (allowed.groupby(["opponent_team", "position", "season"])["ppr_allowed"]
                                      .transform(lambda s: s.shift(1).expanding().mean()))
    df = df.merge(allowed[["opponent_team", "season", "week", "position", "opp_ppr_allowed_avg"]],
                  on=["opponent_team", "season", "week", "position"], how="left", validate="many_to_one")

    team = df.groupby(["team", "season", "week"])["attempts"].sum().reset_index(name="team_att")  # team pass attempts
    team = team.sort_values(["team", "season", "week"])
    team["team_att_avg"] = team.groupby(["team", "season"])["team_att"].transform(
        lambda s: s.shift(1).expanding().mean())
    return df.merge(team[["team", "season", "week", "team_att_avg"]],
                    on=["team", "season", "week"], how="left", validate="many_to_one")


def add_history_flag(df):                                                 # label rows with no history
    no_history = df["fantasy_points_ppr_last1"].isna()
    first_week = df.groupby(["team", "season"])["week"].transform("min")
    late = df["week"] > first_week
    before = df.groupby("player_id")["season"].transform("min") < df["season"]
    df["history_flag"] = np.select(
        [~no_history, no_history & ~late, no_history & late & before, no_history & late & ~before],
        ["ok", "season_opener", "limitation_returning", "limitation_new"], default="ok")
    return df                                                             # table with history_flag


def build_features(clean, schedules, injuries, season):                   # full feature build, one call
    df = clean.sort_values(["player_id", "season", "week"]).reset_index(drop=True)
    week = next_week(schedules, season)
    df = add_upcoming_rows(df, schedules, season, week)
    df = add_rolling_features(df)
    df = add_injury_columns(df, injuries)                                 # self_out + candidates
    df = add_team_and_opponent(df)
    df = add_history_flag(df)
    return df[ID_COLS + FEATURES_V2 + CANDIDATE_COLS + [TARGET]], week