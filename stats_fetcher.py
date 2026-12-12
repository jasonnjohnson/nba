import pandas as pd
from nba_api.stats.endpoints import leagueleaders

# Set to the active NBA season (e.g., '2026-27')
CURRENT_SEASON = "2026-27"

def get_top_nba_leaders(top_n: int = 10, season: str = CURRENT_SEASON) -> dict[str, pd.DataFrame]:
    """Fetches top N players across Points, Assists, Rebounds, Blocks, FG%, and 3P%."""
    leaders = leagueleaders.LeagueLeaders(
        season=season,
        season_type_all_star="Regular Season",
        per_mode48="PerGame",
        stat_category_abbreviation="PTS",
        timeout=60,
    )
    df = leaders.get_data_frames()[0]

    # Convert shooting decimals to clean percentages
    df["FG_PCT_DISPLAY"] = (df["FG_PCT"] * 100).round(1)
    df["FG3_PCT_DISPLAY"] = (df["FG3_PCT"] * 100).round(1)

    categories = {
        "Points (PPG)": ("PTS", ["PLAYER", "TEAM", "GP", "PTS"]),
        "Assists (APG)": ("AST", ["PLAYER", "TEAM", "GP", "AST"]),
        "Rebounds (RPG)": ("REB", ["PLAYER", "TEAM", "GP", "REB"]),
        "Blocks (BPG)": ("BLK", ["PLAYER", "TEAM", "GP", "BLK"]),
        "Field Goal %": ("FG_PCT", ["PLAYER", "TEAM", "GP", "FG_PCT_DISPLAY"]),
        "3-Point %": ("FG3_PCT", ["PLAYER", "TEAM", "GP", "FG3_PCT_DISPLAY"]),
    }

    results = {}
    for label, (sort_col, cols) in categories.items():
        top_df = (
            df.sort_values(by=sort_col, ascending=False)
            .head(top_n)[cols]
            .reset_index(drop=True)
        )
        top_df.index = top_df.index + 1  # 1-based ranking
        top_df.columns = ["Player", "Team", "GP", label]
        results[label] = top_df

    return results
