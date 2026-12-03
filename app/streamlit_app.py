"""Fantasy Football ML: live weekly predictions and results.

Run locally from the repo folder:   streamlit run app/streamlit_app.py
Reads only files committed to the repo (predictions/, reports/, app/data/), so it also runs on Streamlit Community Cloud.
"""

from pathlib import Path                                                   # file paths

import altair as alt                                                       # charts
import pandas as pd                                                        # tables
import streamlit as st                                                     # the web app

# ---------------------------------------------------------------- settings
ROOT = Path(__file__).resolve().parents[1]                                 # repo root (this file is app/streamlit_app.py)
PRED_DIR = ROOT / "predictions" / "2026"                                   # committed weekly predictions
TABLES = ROOT / "reports" / "tables"                                       # results tables
FIGS = ROOT / "reports" / "figures"                                        # saved figures
APP_DATA = ROOT / "app" / "data"                                           # small exports made for the app
REPO_URL = "https://github.com/farazayub06/fantasy-football-ml"            # link shown in the app
POSITIONS = ["QB", "RB", "WR", "TE"]                                       # fixed position order
BLUE, ORANGE = "#2a78d6", "#eb6834"                                        # model = blue, baseline = orange (same as the poster)

NICE = {                                                                   # readable feature names for charts
    "fantasy_points_ppr_season": "Season avg PPR", "fantasy_points_ppr_last3": "Last-3 avg PPR",
    "fantasy_points_ppr_last1": "Last game PPR", "offense_pct_last3": "Snap %", "targets_last3": "Targets",
    "receptions_last3": "Receptions", "carries_last3": "Carries", "target_share_last3": "Target share",
    "air_yards_share_last3": "Air yards share", "wopr_last3": "WOPR", "carry_share_last3": "Carry share",
    "attempts_last3": "Pass attempts", "passing_yards_last3": "Passing yards", "passing_tds_last3": "Passing TDs",
    "passing_interceptions_last3": "Interceptions", "epa_per_att_last3": "EPA per attempt",
    "rushing_yards_last3": "Rushing yards", "catch_rate_last3": "Catch rate", "yards_per_catch_last3": "Yards per catch",
    "yards_per_carry_last3": "Yards per carry", "team_att_avg": "Team pass attempts",
    "opp_ppr_allowed_avg": "Opponent PPR allowed", "implied_total": "Implied team total", "total_line": "Game total",
    "is_home": "Home game", "rest_days": "Rest days",
}

st.set_page_config(page_title="Fantasy Football ML", layout="wide")  # browser tab title; use full width on laptops

st.markdown("""<style>
[class*="st-key-card_"], [data-testid="stMetric"] {          /* every panel and number card */
    border: 1px solid rgba(128, 128, 128, 0.25) !important;  /* thin, soft border (works in light and dark mode) */
    border-radius: 14px !important;                          /* rounded corners */
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);               /* faint shadow so panels lift off the page */
}
[class*="st-key-card_"] { padding: 1.1rem 1.25rem !important; }  /* room inside panels */
[data-testid="stMetric"] { padding: 0.9rem 1.1rem !important; }   /* room inside number cards */
@media (max-width: 640px) {                                  /* phones: less padding so tables fit */
    [class*="st-key-card_"] { padding: 0.8rem 0.7rem !important; }
}
</style>""", unsafe_allow_html=True)                                       # page-wide styling for the panels


def card(name):                                                            # a rounded, bordered panel
    return st.container(border=True, key=f"card_{name}")                   # key gives it the "card_" style above


# ---------------------------------------------------------------- data loading (cached, never crashes)
@st.cache_data(ttl=600)                                                    # reuse for 10 minutes instead of re-reading every click
def read_csv(path):                                                        # read one CSV; None if it's missing or empty
    try:
        return pd.read_csv(path)                                           # normal case
    except (FileNotFoundError, pd.errors.EmptyDataError):                  # file not committed yet / empty
        return None                                                        # callers show a "not available" message


@st.cache_data(ttl=600)                                                    # cached like above
def load_predictions():                                                    # every committed week_XX.csv in one table
    files = [f for f in sorted(PRED_DIR.glob("week_*.csv")) if "_" not in f.stem[5:]]  # week_13.csv yes, week_13_flex.csv no
    if not files:                                                          # no prediction files at all
        return None                                                        # handled by the pages
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)     # stack all weeks
    df["real_role"] = df["real_role"].astype(str).str.lower().eq("true")   # "True"/"False" text -> True/False
    return df                                                              # one row per player per predicted week


preds = load_predictions()                                                 # all weekly predictions
games = read_csv(APP_DATA / "season_2026_games.csv")                       # actual 2026 scores per player-week
players = read_csv(APP_DATA / "players_2026.csv")                          # player info: photo link, injury status
comparison = read_csv(TABLES / "model_comparison_wide.csv")                # 2025 test results
live = read_csv(TABLES / "live_season_record.csv")                         # live scoring by week
importance = read_csv(TABLES / "feature_importance.csv")                   # what the model relies on

CURRENT_WEEK = int(preds["week"].max()) if preds is not None else None     # newest predicted week
this_week = preds[preds["week"] == CURRENT_WEEK] if preds is not None else None  # that week's predictions


@st.cache_data(ttl=600)                                                    # cached player list
def player_directory(_players, _preds):                                    # everyone the app knows about (underscore = don't hash)
    frames = []                                                            # sources to combine
    cols = ["player_id", "player_display_name", "position", "team"]        # columns we need
    if _players is not None:                                               # players seen in 2026 games
        frames.append(_players[cols])
    if _preds is not None:                                                 # players with predictions
        frames.append(_preds.sort_values("week")[cols])                    # latest week last
    if not frames:                                                         # nothing available
        return pd.DataFrame(columns=cols + ["label"])                      # empty directory
    d = pd.concat(frames).drop_duplicates("player_id", keep="last")        # one row per player, most recent team
    d["label"] = d["player_display_name"] + " (" + d["position"] + ", " + d["team"] + ")"  # what the search box shows
    return d.sort_values("player_display_name").reset_index(drop=True)    # alphabetical


directory = player_directory(players, preds)                               # build it once
label_to_id = dict(zip(directory["label"], directory["player_id"]))        # search label -> player_id


# ---------------------------------------------------------------- navigation state (home/tabs <-> player page)
if "player_id" not in st.session_state:                                    # first visit in this browser session
    st.session_state.player_id = st.query_params.get("player")             # allow links like ...?player=00-0039139
if "table_version" not in st.session_state:                                # used to clear the table's row selection
    st.session_state.table_version = 0


def open_player(pid):                                                      # show a player's page
    st.session_state.player_id = pid                                       # remember who
    st.query_params["player"] = pid                                        # put it in the URL (shareable)


def close_player():                                                        # leave the player page ("exit search")
    st.session_state.player_id = None                                      # nobody selected
    st.query_params.clear()                                                # clean URL
    for key in ["search_home", "search_week"]:                             # empty both search boxes
        st.session_state[key] = None
    st.session_state.table_version += 1                                    # new table key = row selection cleared


def on_search(key):                                                        # runs when a search box changes
    label = st.session_state[key]                                          # what was picked
    if label in label_to_id:                                               # a real player
        open_player(label_to_id[label])                                    # go to his page


def search_box(key, label="Find a player"):                                # the player search box (used on 2 pages)
    st.selectbox(label, directory["label"], index=None, key=key,           # empty until someone types
                 placeholder="Type a player's name...", on_change=on_search, args=(key,))


# ---------------------------------------------------------------- small helpers
def grouped_bars(df, x, height=300):                                       # model vs baseline bar chart
    chart = (alt.Chart(df).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)  # bars with rounded tops
             .encode(x=alt.X(f"{x}:N", sort=POSITIONS + ["ALL"], title=None,         # groups along the bottom
                             axis=alt.Axis(labelAngle=0)),                                 # flat labels
                     xOffset=alt.XOffset("series:N", sort=["Baseline (last 3 avg)", "Our model"]),  # 2 bars per group
                     y=alt.Y("mae:Q", title="Avg points missed (MAE)"),             # bar height = error
                     color=alt.Color("series:N", sort=["Baseline (last 3 avg)", "Our model"],
                                     scale=alt.Scale(range=[ORANGE, BLUE]),
                                     legend=alt.Legend(orient="bottom", title=None)),
                     tooltip=[x, "series", alt.Tooltip("mae:Q", format=".2f")])     # hover / tap details
             .properties(height=height))
    st.altair_chart(chart, width="stretch")                                # fill the screen width


def pct(change):                                                           # error change as text with a real minus sign
    return f"{'−' if change < 0 else '+'}{abs(change):.1f}%"               # e.g. −10.3% (negative = less error = better)


def initials_badge(name):                                                  # placeholder when there's no photo
    letters = "".join(w[0] for w in str(name).split()[:2]).upper()         # e.g. "JG"
    st.markdown(f"<div style='width:120px;height:120px;border-radius:60px;background:#e4e3df;"
                f"display:flex;align-items:center;justify-content:center;font-size:40px;"
                f"color:#52514e;font-weight:600'>{letters}</div>", unsafe_allow_html=True)  # grey circle with initials


# ---------------------------------------------------------------- player page
def player_page(pid):                                                      # everything about one player
    st.button("← Back to home", on_click=close_player)                    # exit the search
    row = directory[directory["player_id"] == pid]                         # look him up
    if row.empty:                                                          # unknown ID (e.g. an old link)
        st.error("Player not found. He may not have played in 2026.")      # friendly error
        return                                                             # nothing else to show
    info = row.iloc[0]                                                     # name, position, team
    extra = players[players["player_id"] == pid] if players is not None else pd.DataFrame()  # photo + injury info

    header = card("player_header")                                         # panel: photo + name
    photo_col, text_col = header.columns([1, 3])                           # photo left, details right (stacks on phones)
    with photo_col:
        url = extra["headshot_url"].iloc[0] if not extra.empty and "headshot_url" in extra else None  # photo link
        if isinstance(url, str) and url.startswith("http"):                # we have a photo link
            st.image(url, width=140)                                       # show it
        else:
            initials_badge(info["player_display_name"])                    # no photo -> initials
    with text_col:
        st.header(info["player_display_name"])                             # name
        st.caption(f"{info['position']} · {info['team']}")                 # position and team
        status = extra["injury_status"].iloc[0] if not extra.empty and "injury_status" in extra else None
        if isinstance(status, str) and status.strip():                     # listed on the injury report
            st.warning(f"Injury report (week {int(extra['injury_week'].iloc[0])}): {status}")

    # --- this week's prediction (with the "no prediction" cases)
    panel = card("player_pred")                                            # panel: this week's prediction
    panel.subheader(f"Week {CURRENT_WEEK} prediction" if CURRENT_WEEK else "This week's prediction")
    mine = this_week[this_week["player_id"] == pid] if this_week is not None else pd.DataFrame()  # his row, if any
    if this_week is None:                                                  # no prediction files at all
        panel.info("No predictions available yet.")
    elif mine.empty:                                                       # not in this week's file
        panel.info(f"No prediction for week {CURRENT_WEEK}. He may be on a bye, ruled Out on the injury report, "
                "or hasn't played in the last 3 weeks.")
    elif not mine["real_role"].iloc[0]:                                    # backup / limited role
        panel.info("No prediction available: this player hasn't had a regular role recently "
                "(under 25% of snaps over his last 3 games), and the model only reports players with a real role.")
    else:                                                                  # normal case
        p = mine.iloc[0]                                                   # his prediction row
        c1, c2, c3 = panel.columns(3)                                      # 3 numbers side by side (stack on phones)
        c1.metric("Our prediction", f"{p['pred_model']:.1f} pts")          # the model
        c2.metric("Baseline (last 3 avg)", f"{p['pred_baseline2']:.1f} pts")  # the baseline
        c3.metric("Opponent", p["opponent_team"])                          # who he plays

    # --- recent games
    mine_games = games[games["player_id"] == pid].sort_values("week") if games is not None else pd.DataFrame()
    panel = card("player_last3")                                           # panel: last 3 games
    panel.subheader("Last 3 games")
    if mine_games.empty:                                                   # no 2026 games
        panel.info("No games played this season yet.")
    else:
        last3 = mine_games.tail(3).copy()                                  # most recent 3
        last3["game"] = "Wk " + last3["week"].astype(str)                  # short bar labels (opponent in the tooltip)
        bars = (alt.Chart(last3).mark_bar(color=BLUE, cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
                .encode(x=alt.X("game:N", sort=None, title=None, axis=alt.Axis(labelAngle=0)),  # keep game order, flat labels
                        y=alt.Y("fantasy_points_ppr:Q", title="PPR points"),
                        tooltip=["game", "opponent_team", alt.Tooltip("fantasy_points_ppr:Q", format=".1f"),
                                 alt.Tooltip("offense_pct:Q", format=".0%", title="snap %")])
                .properties(height=200))
        panel.altair_chart(bars, width="stretch")                          # small bar chart
        snap = last3["offense_pct"].iloc[-1]                               # snap share last game
        if pd.notna(snap):
            panel.caption(f"Snap share last game: {snap:.0%}")

    # --- season panel: earlier predictions vs actual scores
    panel = card("player_season")                                          # panel: season so far
    panel.subheader("This season: predictions vs actual")
    mine_preds = preds[(preds["player_id"] == pid) & preds["real_role"]] if preds is not None else pd.DataFrame()
    if mine_games.empty and mine_preds.empty:                              # nothing to show
        panel.info("No 2026 data for this player.")
        return
    actual = mine_games[["week", "opponent_team", "fantasy_points_ppr"]] if not mine_games.empty else \
        pd.DataFrame(columns=["week", "opponent_team", "fantasy_points_ppr"])
    pred_cols = mine_preds[["week", "opponent_team", "pred_model"]] if not mine_preds.empty else \
        pd.DataFrame(columns=["week", "opponent_team", "pred_model"])
    season = actual.merge(pred_cols, on="week", how="outer", suffixes=("", "_p"))  # one row per week
    season["opponent_team"] = season["opponent_team"].fillna(season["opponent_team_p"])  # opponent from either source
    season = season.sort_values("week")                                    # week order

    long = pd.concat([                                                     # long format for the chart
        season[["week", "fantasy_points_ppr"]].rename(columns={"fantasy_points_ppr": "points"}).assign(series="Actual"),
        season[["week", "pred_model"]].rename(columns={"pred_model": "points"}).assign(series="Our prediction"),
    ]).dropna(subset=["points"])
    line = (alt.Chart(long).mark_line(point=alt.OverlayMarkDef(size=60))   # lines with dots
            .encode(x=alt.X("week:O", title="Week", axis=alt.Axis(labelAngle=0)), y=alt.Y("points:Q", title="PPR points"),
                    color=alt.Color("series:N", scale=alt.Scale(domain=["Actual", "Our prediction"], range=["#3d3d3a", BLUE]),
                                    legend=alt.Legend(orient="bottom", title=None)),
                    tooltip=["week", "series", alt.Tooltip("points:Q", format=".1f")])
            .properties(height=260))
    panel.altair_chart(line, width="stretch")                              # chart of the season

    predicted = season.dropna(subset=["pred_model"]).copy()                # only weeks we predicted
    if predicted.empty:                                                    # no earlier predictions
        panel.caption("No live predictions for this player yet (live predictions started in week 12).")
    else:
        predicted["Missed by"] = (predicted["pred_model"] - predicted["fantasy_points_ppr"]).abs().round(1)  # error
        table = predicted.rename(columns={"week": "Week", "opponent_team": "Opp",                 # readable names
                                          "pred_model": "Predicted", "fantasy_points_ppr": "Actual"})
        table = table[["Week", "Opp", "Predicted", "Actual", "Missed by"]]                     # columns to show
        for c in ["Predicted", "Actual", "Missed by"]:                                          # numbers -> text, blank -> dash
            table[c] = table[c].map(lambda v: "—" if pd.isna(v) else f"{v:.1f}")
        panel.dataframe(table, hide_index=True, width="stretch")                                # small table
        panel.caption("— under Actual = game not played yet.")


# ---------------------------------------------------------------- tab: home
def home_tab():
    intro = card("home_intro")                                             # panel: question + search
    with intro:
        home_intro()
    c1, c2, c3 = st.columns(3)                                             # headline numbers (each its own card)
    home_metrics(c1, c2, c3)
    with card("home_guide"):                                               # panel: guide to the tabs
        st.markdown("**What's here**\n"
                    "- **This Week**: every prediction for the upcoming games, made before kickoff\n"
                    "- **Results**: how much better than the baseline the model is, on 2025 and live in 2026\n"
                    "- **How it works**: the data, the model, what it relies on, and where it fails")
        st.caption(f"Data: nflverse. Code and full write-up: [GitHub]({REPO_URL})")


def home_intro():                                                          # research question + search box
    st.markdown("### Can machine learning beat a simple average at predicting fantasy points?")  # the research question
    st.write("We predict every QB, RB, WR and TE's PPR fantasy points each week, and compare against a simple "
             "baseline: the player's average over his last 3 games.")
    search_box("search_home")                                              # start here: find a player


def home_metrics(c1, c2, c3):                                              # the 3 headline numbers
    if comparison is not None:                                             # 2025 test result
        r = comparison[(comparison["players"] == "real_role") & (comparison["position"] == "ALL")]
        if not r.empty:
            c1.metric("2025 test season: error vs baseline", pct(-r["Final vs B2 (%)"].iloc[0]))
    if live is not None and not live.empty:                                # latest live week
        lr = live[(live["players"] == "real_role") & (live["position"] == "ALL")].sort_values("week")
        if not lr.empty:
            w = lr.iloc[-1]
            c2.metric(f"Live week {int(w['week'])}: error vs baseline", pct(-w["model_vs_base_pct"]))
    if this_week is not None:                                              # this week's predictions
        c3.metric(f"Week {CURRENT_WEEK} predictions", f"{int(this_week['real_role'].sum())} players")


# ---------------------------------------------------------------- tab: this week
def this_week_tab():
    if this_week is None or this_week.empty:                               # nothing committed yet
        st.info("No predictions available yet.")
        return
    with card("week"):                                                     # panel: the whole table section
        this_week_body()


def this_week_body():                                                      # contents of the This Week panel
    st.markdown(f"### Week {CURRENT_WEEK} predictions")
    st.caption("Committed to GitHub before kickoff (see the commit history). Only players with a real role are listed.")
    search_box("search_week", "Open a player")                             # jump straight to a player

    f1, f2 = st.columns(2)                                                 # filters (stack on phones)
    pos = f1.selectbox("Position", ["All"] + POSITIONS)                    # position filter
    teams = sorted(this_week["team"].dropna().unique())                    # teams playing this week
    team = f2.selectbox("Team", ["All"] + teams)                           # team filter

    table = this_week[this_week["real_role"]].copy()                       # real-role players only
    if pos != "All":
        table = table[table["position"] == pos]                            # apply position filter
    if team != "All":
        table = table[table["team"] == team]                               # apply team filter
    if table.empty:                                                        # filters matched nobody
        st.info("No players match these filters.")
        return
    table = table.sort_values("pred_model", ascending=False).reset_index(drop=True)  # best projection first
    show = pd.DataFrame({"Player": table["player_display_name"] + " · " + table["position"],   # name + position in one column
                         "Pred": table["pred_model"], "Base": table["pred_baseline2"]})        # 3 columns fit a phone
    narrow = {c: st.column_config.NumberColumn(width=60, format="%.1f") for c in ["Pred", "Base"]}  # short number columns (pixels)
    narrow["Player"] = st.column_config.TextColumn(width=165)              # fixed width so all 3 columns fit a phone
    event = st.dataframe(show, hide_index=True, width="stretch", height=460, column_config=narrow,
                         on_select="rerun", selection_mode="single-row",   # tapping a row selects it
                         key=f"week_table_{st.session_state.table_version}")
    if event.selection.rows:                                               # a row was tapped
        open_player(table.loc[event.selection.rows[0], "player_id"])       # open that player
        st.rerun()                                                         # redraw as the player page
    st.caption("Tap a row to open the player (opponent and details are on his page). "
               "Pred = our model, Base = average of his last 3 games (PPR points).")


# ---------------------------------------------------------------- tab: results
def results_tab():
    with card("results_2025"):                                             # panel: 2025 test
        results_2025()
    with card("results_live"):                                             # panel: live record
        results_live()


def results_2025():                                                        # 2025 test section
    if comparison is None:                                                 # results file missing
        st.info("Results not available yet.")
    else:
        rr = comparison[comparison["players"] == "real_role"]              # headline group
        all_row = rr[rr["position"] == "ALL"]
        if not all_row.empty:
            st.metric("2025 test: error vs baseline",
                      pct(-all_row["Final vs B2 (%)"].iloc[0]))            # headline number
            st.caption(f"Players with a real role. Average points missed per game: baseline {all_row['Baseline 2: last 3 avg'].iloc[0]:.2f} → "
                       f"our model {all_row['Linear regression (median)'].iloc[0]:.2f}")
        long = pd.concat([                                                 # model and baseline as 2 series
            rr[["position", "Baseline 2: last 3 avg"]].rename(columns={"Baseline 2: last 3 avg": "mae"}).assign(series="Baseline (last 3 avg)"),
            rr[["position", "Linear regression (median)"]].rename(columns={"Linear regression (median)": "mae"}).assign(series="Our model"),
        ])
        grouped_bars(long, "position")                                     # bar chart by position
        st.caption("2025 was never used to choose the model (all choices were made on 2024), so it's a fair test.")


def results_live():                                                        # live 2026 section
    st.markdown("### Live 2026 record")
    if live is None or live.empty:                                         # nothing scored yet
        st.info("No live weeks scored yet.")
        return
    lr = live[live["players"] == "real_role"]                              # headline group
    for w, g in lr.groupby("week"):                                        # one line per scored week
        a = g[g["position"] == "ALL"].iloc[0]
        st.write(f"**Week {int(w)}:** model {a['model_mae']:.2f} vs baseline {a['baseline_mae']:.2f} points missed "
                 f"(**{pct(-a['model_vs_base_pct'])}** error, {int(a['games'])} players)")
    weeks = sorted(lr["week"].unique())                                    # scored weeks
    wk = st.selectbox("Week", weeks, index=len(weeks) - 1)                 # pick a week (newest by default)
    g = lr[lr["week"] == wk]
    long = pd.concat([
        g[["position", "baseline_mae"]].rename(columns={"baseline_mae": "mae"}).assign(series="Baseline (last 3 avg)"),
        g[["position", "model_mae"]].rename(columns={"model_mae": "mae"}).assign(series="Our model"),
    ])
    grouped_bars(long, "position", height=260)                             # that week's bars
    st.caption("One week is a small sample; the 2025 season is the main evidence.")


# ---------------------------------------------------------------- tab: how it works
def how_tab():
    with card("how_pipeline"):                                             # panel: pipeline + description
        how_pipeline()
    with card("how_importance"):                                           # panel: feature importance
        how_importance()
    with card("how_fails"):                                                # panel: where it fails
        how_fails()


def how_pipeline():                                                        # pipeline steps and description
    st.markdown("### How it works")
    st.markdown("1. **Data:** nflverse, 2020-2026  \n2. **Clean:** QB/RB/WR/TE, regular season  \n"   # readable on any screen
                "3. **Features:** 26, from past games only  \n4. **Split:** train 2020-24, tune 2024, test 2025  \n"
                "5. **Model:** median linear regression per position  \n6. **Evaluate:** vs last-3 average, 2025 + live 2026")
    if (FIGS / "pipeline_diagram.png").exists():                           # full diagram, folded away (small on phones)
        with st.expander("See the pipeline diagram"):
            st.image(str(FIGS / "pipeline_diagram.png"), width="stretch")
    st.markdown(
        "**Data:** nflverse player stats, schedules, Vegas lines, snap counts and injury reports, 2020-2026.  \n"
        "**Features:** 26 numbers built only from games **before** the one we predict (recent points, targets, "
        "snap %, role shares, Vegas implied team total, opponent strength), so the model never sees the future.  \n"
        "**Model:** a median linear regression, one per position, trained on 2020-2024, chosen on 2024, tested once on 2025.")


def how_importance():                                                      # what the model relies on
    st.markdown("### What the model relies on")
    if importance is None:
        st.info("Feature importance not available.")
    else:
        pos = st.selectbox("Position", POSITIONS, index=3, key="imp_pos")  # one position at a time (TE default)
        top = importance[importance["position"] == pos].nlargest(10, "mae_increase").copy()  # its top 10
        top["Feature"] = top["feature"].map(NICE).fillna(top["feature"])   # readable names
        bars = (alt.Chart(top).mark_bar(color=BLUE)
                .encode(y=alt.Y("Feature:N", sort="-x", title=None, axis=alt.Axis(labelLimit=200)),  # full names
                        x=alt.X("mae_increase:Q", title="Accuracy lost when scrambled (pts)"),
                        tooltip=["Feature", alt.Tooltip("mae_increase:Q", format=".3f")])
                .properties(height=320))
        st.altair_chart(bars, width="stretch")
        if pos == "QB":                                                    # the known artifact
            st.warning("QB receiving features rank high only because a few QBs caught their own tipped passes; "
                       "the model over-weights these rare values, so they aren't a real signal.")


def how_fails():                                                           # where it fails
    st.markdown("### Where it fails")
    st.markdown(
        "- **Touchdown spikes:** in games with 2+ TDs the model guesses far too low (e.g. Jahmyr Gibbs, 2025 week 12: "
        "predicted 15.1, scored 55.4).\n"
        "- **Sudden role changes:** a backup forced to start (e.g. Malik Willis, 2025 week 17: predicted 3.9, scored 31.5).\n"
        "- **Very right:** when a big game is a player's normal game (e.g. Patrick Mahomes, 2025 week 8: predicted 22.0, scored 23.0).")
    st.caption("We predict the typical game, not the average: much better in normal weeks, slightly worse in touchdown weeks.")
    st.link_button("See the code on GitHub", REPO_URL)                     # repo link


# ---------------------------------------------------------------- page layout
st.title("Fantasy Football ML")                                        # app title
st.caption("Weekly PPR predictions for every QB, RB, WR and TE, tested against a simple baseline.")

if st.session_state.player_id:                                             # a player is selected -> his page
    player_page(st.session_state.player_id)
else:                                                                      # otherwise the 4 tabs
    t_home, t_week, t_results, t_how = st.tabs(["Home", "This Week", "Results", "How it works"])
    with t_home:
        home_tab()
    with t_week:
        this_week_tab()
    with t_results:
        results_tab()
    with t_how:
        how_tab()