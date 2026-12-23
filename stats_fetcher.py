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