"""List the episodes of a TV show using the free TVmaze API.

Usage:  python tvmaze_episodes.py "big bang theory"
"""
import hashlib
import json
import os
import sys
import time
from pathlib import Path

if sys.version_info < (3, 10):
    sys.exit("Python 3.10 or newer is required.")

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_URL = "https://api.tvmaze.com"
# Next to this script (not the current folder), unless TVMAZE_CACHE_DIR says otherwise.
CACHE_DIR = Path(os.environ.get("TVMAZE_CACHE_DIR") or Path(__file__).resolve().parent / ".tvmaze_cache")
CACHE_TTL = 24 * 60 * 60  # seconds; episode lists rarely change


def make_session() -> requests.Session:
    """One reusable session that retries on rate limits and server errors."""
    session = requests.Session()
    retry = Retry(
        total=3,
        backoff_factor=1,  # waits 1s, 2s, 4s between attempts
        status_forcelist=[429, 500, 502, 503, 504],
        respect_retry_after_header=True,
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.headers["User-Agent"] = "tvmaze-episode-finder-student-project/1.0 (+https://github.com/janisfrancis/individual-projects)"
    return session


def get_json(session: requests.Session, path: str, params: dict | None = None):
    """GET a path, with a timeout, a simple file cache and clear errors."""
    # Hash the request into the file name: user input (the show name) never becomes a path,
    # so odd characters, "..", slashes or very long queries cannot break or escape the cache folder.
    key = hashlib.sha256((path + json.dumps(params or {}, sort_keys=True)).encode()).hexdigest()
    cache_file = CACHE_DIR / f"{key}.json"

    try:
        if time.time() - cache_file.stat().st_mtime < CACHE_TTL:
            return json.loads(cache_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass  # no cache yet, or a damaged file: fetch again

    response = session.get(BASE_URL + path, params=params, timeout=10)
    if response.status_code == 404:
        raise LookupError("TVmaze found nothing for this request")
    response.raise_for_status()  # any other 4xx/5xx becomes an exception

    try:
        data = response.json()
    except ValueError as error:
        raise LookupError("TVmaze sent an answer that is not valid JSON") from error

    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(json.dumps(data), encoding="utf-8")
    except OSError:
        pass  # caching is optional; the answer is still usable
    return data


def list_episodes(show_name: str) -> None:
    session = make_session()
    try:
        show = get_json(session, "/singlesearch/shows", {"q": show_name})
    except LookupError:
        raise LookupError(f"No TV show matches {show_name!r}") from None
    episodes = get_json(session, f"/shows/{show['id']}/episodes")

    print(f"{show['name']}: {len(episodes)} episodes\n")
    for ep in episodes:
        number = f"E{ep['number']:02d}" if ep.get("number") is not None else " special"
        print(f"S{ep['season']:02d}{number}  {ep.get('airdate') or 'no date':10}  {ep.get('name') or 'TBA'}")
    print("\nData: TVmaze.com (CC BY-SA 4.0)")


if __name__ == "__main__":
    if len(sys.argv) < 2 or not " ".join(sys.argv[1:]).strip():
        sys.exit('Usage: python tvmaze_episodes.py "show name"')
    try:
        list_episodes(" ".join(sys.argv[1:]).strip())
    except (LookupError, requests.RequestException) as error:
        sys.exit(f"Could not fetch episodes: {error}")
