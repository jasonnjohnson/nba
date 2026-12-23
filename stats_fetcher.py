<<<<<<< HEAD
import time
import requests
from nba_api.stats.endpoints import leaguedashteamstats

NBA_HEADERS = {
    "Host": "stats.nba.com",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:124.0) "
        "Gecko/20100101 Firefox/124.0"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nba.com/",
    "Origin": "https://www.nba.com",
    "Connection": "keep-alive",
}


def _fetch_team_measure(
    measure_type: str,
    season: str = CURRENT_SEASON,
    per_mode: str = "PerGame",
    timeout: int = 25,
    retries: int = 3,
) -> pd.DataFrame:
    """Fetches a LeagueDashTeamStats table with retry/backoff for stats.nba.com."""
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            print(
                f"[stats_fetcher] {measure_type} attempt {attempt}/{retries}...",
                flush=True,
            )
            endpoint = leaguedashteamstats.LeagueDashTeamStats(
                season=season,
                season_type_all_star="Regular Season",
                per_mode_detailed=per_mode,
                measure_type_detailed_defense=measure_type,
                headers=NBA_HEADERS,
                timeout=timeout,
            )
            df = endpoint.get_data_frames()[0]
            time.sleep(1.5)  # brief pause before the next endpoint call
            return df
        except (requests.exceptions.ReadTimeout, requests.exceptions.ConnectionError) as exc:
            last_err = exc
            sleep_for = 5 * attempt
            print(
                f"[stats_fetcher] {measure_type} timed out ({exc}); retrying in {sleep_for}s...",
                flush=True,
            )
            time.sleep(sleep_for)

    raise RuntimeError(f"Failed to fetch {measure_type} after {retries} attempts") from last_err
=======
import pandas as pd
from nba_api.stats.endpoints import leaguedashteamstats

CURRENT_SEASON = "2026-27"
REQUEST_TIMEOUT = 60


def _fetch_team_measure(
    measure_type: str,
    season: str = CURRENT_SEASON,
    per_mode: str = "PerGame",
    timeout: int = REQUEST_TIMEOUT,
) -> pd.DataFrame:
    """Fetches a single LeagueDashTeamStats measure table."""
    endpoint = leaguedashteamstats.LeagueDashTeamStats(
        season=season,
        season_type_all_star="Regular Season",
        per_mode_detailed=per_mode,
        measure_type_detailed_defense=measure_type,
        timeout=timeout,
    )
    return endpoint.get_data_frames()[0]


def _rank_table(
    df: pd.DataFrame,
    sort_col: str,
    value_col: str,
    label: str,
    top_n: int,
    ascending: bool = False,
    extra_cols: list[str] | None = None,
) -> pd.DataFrame:
    """Returns a 1-based ranked leaderboard DataFrame for a team metric."""
    extra_cols = extra_cols or []
    cols = ["TEAM_NAME", "GP", value_col] + extra_cols
    ranked = (
        df.sort_values(by=sort_col, ascending=ascending)
        .head(top_n)[cols]
        .reset_index(drop=True)
    )
    ranked.index = ranked.index + 1
    rename_map = {"TEAM_NAME": "Team", value_col: label}
    if "FG3_PCT_DISPLAY" in extra_cols:
        rename_map["FG3_PCT_DISPLAY"] = "3P %"
    if "FG3A" in extra_cols:
        rename_map["FG3A"] = "3PA/G"
    ranked = ranked.rename(columns=rename_map)
    return ranked


def get_top_nba_leaders(
    top_n: int = 10,
    season: str = CURRENT_SEASON,
    timeout: int = REQUEST_TIMEOUT,
) -> dict[str, pd.DataFrame]:
    """Fetches top N NBA teams across all 10 requested efficiency and shooting metrics."""
    print(f"[stats_fetcher] Fetching Base team stats ({season})...", flush=True)
    base_df = _fetch_team_measure("Base", season=season, per_mode="PerGame", timeout=timeout)

    print(f"[stats_fetcher] Fetching Advanced team stats ({season})...", flush=True)
    adv_df = _fetch_team_measure("Advanced", season=season, per_mode="PerGame", timeout=timeout)

    print(f"[stats_fetcher] Fetching Four Factors team stats ({season})...", flush=True)
    ff_df = _fetch_team_measure("Four Factors", season=season, per_mode="PerGame", timeout=timeout)

    # Merge on TEAM_ID while keeping clean Base columns
    merged = base_df[["TEAM_ID", "TEAM_NAME", "GP", "PLUS_MINUS", "FG3A", "FG3_PCT"]].merge(
        adv_df[["TEAM_ID", "OFF_RATING", "DEF_RATING", "NET_RATING", "PACE"]],
        on="TEAM_ID",
        how="inner",
    )

    ff_keep = ["TEAM_ID"]
    for col in ("EFG_PCT", "TM_TOV_PCT", "OREB_PCT", "FTA_RATE"):
        if col in ff_df.columns:
            ff_keep.append(col)
    merged = merged.merge(ff_df[ff_keep], on="TEAM_ID", how="inner")

    # Normalize percentages and rates for readable tables
    merged["NET_RATING_VAL"] = merged["NET_RATING"].round(1)
    merged["OFF_RATING_VAL"] = merged["OFF_RATING"].round(1)
    merged["DEF_RATING_VAL"] = merged["DEF_RATING"].round(1)
    merged["PACE_VAL"] = merged["PACE"].round(1)
    merged["DIFF_VAL"] = merged["PLUS_MINUS"].round(1)
    merged["FG3_PCT_DISPLAY"] = (merged["FG3_PCT"] * 100).round(1)
    merged["FG3A"] = merged["FG3A"].round(1)

    if "EFG_PCT" in merged.columns:
        merged["EFG_VAL"] = (merged["EFG_PCT"] * 100).round(1)
    else:
        merged["EFG_VAL"] = ((base_df["FGM"] + 0.5 * base_df["FG3M"]) / base_df["FGA"] * 100).round(1)

    if "TM_TOV_PCT" in merged.columns:
        merged["TOV_PCT_VAL"] = merged["TM_TOV_PCT"].round(1)
    else:
        merged["TOV_PCT_VAL"] = (adv_df["TM_TOV_PCT"] * 100).round(1)

    if "OREB_PCT" in merged.columns:
        merged["ORB_PCT_VAL"] = (merged["OREB_PCT"] * 100).round(1)
    else:
        merged["ORB_PCT_VAL"] = (adv_df["OREB_PCT"] * 100).round(1)

    if "FTA_RATE" in merged.columns:
        merged["FTR_VAL"] = merged["FTA_RATE"].round(3)
    else:
        merged["FTR_VAL"] = (base_df["FTA"] / base_df["FGA"]).round(3)

    # Composite 3P% + 3PA Volume score (z-score sum) for ranking category #10
    z_pct = (merged["FG3_PCT"] - merged["FG3_PCT"].mean()) / (merged["FG3_PCT"].std() or 1)
    z_vol = (merged["FG3A"] - merged["FG3A"].mean()) / (merged["FG3A"].std() or 1)
    merged["THREE_PT_INDEX"] = (z_pct + z_vol).round(2)

    return {
        "Net Rating": _rank_table(merged, "NET_RATING", "NET_RATING_VAL", "Net Rtg", top_n),
        "Offensive Rating": _rank_table(merged, "OFF_RATING", "OFF_RATING_VAL", "Off Rtg", top_n),
        "Defensive Rating": _rank_table(
            merged, "DEF_RATING", "DEF_RATING_VAL", "Def Rtg", top_n, ascending=True
        ),
        "Effective FG% (eFG%)": _rank_table(merged, "EFG_VAL", "EFG_VAL", "eFG %", top_n),
        "Turnover Rate (TOV%)": _rank_table(
            merged, "TOV_PCT_VAL", "TOV_PCT_VAL", "TOV %", top_n, ascending=True
        ),
        "Offensive Rebounding % (ORB%)": _rank_table(
            merged, "ORB_PCT_VAL", "ORB_PCT_VAL", "ORB %", top_n
        ),
        "Free Throw Rate (FTr)": _rank_table(merged, "FTR_VAL", "FTR_VAL", "FTr", top_n),
        "Pace": _rank_table(merged, "PACE", "PACE_VAL", "Pace", top_n),
        "Point Differential": _rank_table(merged, "PLUS_MINUS", "DIFF_VAL", "Diff / G", top_n),
        "3P% & 3PA Volume": _rank_table(
            merged,
            "THREE_PT_INDEX",
            "THREE_PT_INDEX",
            "3P Index",
            top_n,
            extra_cols=["FG3_PCT_DISPLAY", "FG3A"],
        ),
    }
>>>>>>> 9384262a9a5fc52391343c49ef75b73b939c3115
