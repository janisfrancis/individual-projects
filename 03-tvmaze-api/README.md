# TVmaze API: Episode Finder

![Screenshot](screenshots/show.png)
<!-- TODO: add screenshots/show.png -->

Originally developed in its own repository,
[janisfrancis/TVMaze-Episode-Finder](https://github.com/janisfrancis/TVMaze-Episode-Finder),
which holds the full commit history. This folder is the submitted copy.

## Purpose

Search any TV series and see every episode that has aired, grouped by season. There are two parts:

| File | What it is |
| --- | --- |
| `index.html` | The web page. One self-contained file (HTML, CSS and JavaScript). The browser calls TVmaze directly. |
| `tvmaze_episodes.py` | A command-line version in Python, with caching, retries and error handling. |

The web page also shows the latest and next episode with a countdown, season cards, watched
tracking, a *Following* list, *Popular today* and the main cast with links to their other series.

## Data collection

All data comes from the free, public [TVmaze API](https://www.tvmaze.com/api). It needs no API key.

- Search: `GET /search/shows?q=<name>`
- A show with seasons, episodes, cast and next/previous episode in one request:
  `GET /shows/<id>?embed[]=seasons&embed[]=episodes&embed[]=cast&embed[]=nextepisode&embed[]=previousepisode`
- Extras: `GET /shows/<id>/images`, `GET /shows/<id>/episodes?specials=1`,
  `GET /people/<id>/castcredits`, `GET /schedule` and `GET /schedule/web` for *Popular today*.
- Only episodes with an air date of today or earlier are listed.

## Data persistence

- **Web page:** watched episodes, followed series and the sort order are saved in the browser's
  `localStorage`. They stay on that device and browser; there is no account or server.
- **Python CLI:** API responses are cached for 24 hours in a `.tvmaze_cache/` folder (excluded by `.gitignore`)
  to avoid repeating requests.
- **Why:** the data is personal preference data that only matters on one device, and TVmaze is
  the source of truth for show data, so there is nothing else worth storing.

## User interaction

- **Web page:** type a series name, pick a match, browse seasons with the cards or the ← and → keys,
  tick episodes as watched, star a series to follow it.
- **CLI:** `python tvmaze_episodes.py "big bang theory"` prints every episode as `S01E01  date  title`.

## Setup

**Web page:** open `index.html` in a browser. Nothing to install. If the browser blocks anything
when opened as a file, serve the folder:

```bash
cd 03-tvmaze-api
python3 -m http.server 8000      # then visit http://localhost:8000
```

**CLI** (Python 3.10 or newer):

```bash
cd 03-tvmaze-api
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python tvmaze_episodes.py "big bang theory"
```

Configuration: none. No API key is needed.

## Learning

<!-- TODO (in your own words): what you learned, one challenge you hit, and how you approached it. -->

## Limitations and assistance

- Data coverage varies: older or less-watched shows may lack images, ratings or summaries; the page hides missing fields.
- *Popular today* ranks by TVmaze's popularity score, because TVmaze has no view counts.
- Watched and followed lists do not sync between devices.
- <!-- TODO: anything else incomplete -->
- **AI tools:** <!-- e.g. Claude Code was used to ... -->
- **Tutorials / external code:** <!-- list or "None" -->

## Data licence

Show and episode data © [TVmaze.com](https://www.tvmaze.com/api), licensed
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The credit stays in the page footer.
