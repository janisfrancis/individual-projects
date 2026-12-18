# TVmaze API: Episode Finder

![Series page for The Big Bang Theory: header with poster, rating and summary, facts, latest episode and season cards](screenshots/show.png)

Start page with *Popular today*: [screenshots/home.png](screenshots/home.png)

Originally developed in a separate repository earlier in the course. This folder is the submitted copy;
it was copied without the earlier commit history (see Learning).

**Live version:** [https://janisfrancis.github.io/individual-projects/03-tvmaze-api/](https://janisfrancis.github.io/individual-projects/03-tvmaze-api/) (GitHub Pages)

## Purpose

Search any TV series and see every episode that has aired, grouped by season. There are two parts:

| File | What it is |
| --- | --- |
| `index.html` | The web page. One self-contained file (HTML, CSS and JavaScript). The browser calls TVmaze directly. |
| `tvmaze_episodes.py` | A command-line version in Python, with caching, retries and error handling. |

The web page also shows the latest and next episode with a countdown, season cards, watched
tracking, a *Following* list, *Popular today* and the main cast with links to their other series.

## Data collection

All data comes from the free, public [TVmaze API](https://www.tvmaze.com/api) over HTTPS. It needs no API key.

- Search: `GET /search/shows?q=<name>` (web page) and `GET /singlesearch/shows?q=<name>` (CLI, best match only)
- A show with seasons, episodes, cast and next/previous episode in one request:
  `GET /shows/<id>?embed[]=seasons&embed[]=episodes&embed[]=cast&embed[]=nextepisode&embed[]=previousepisode`
- Extras: `GET /shows/<id>/images`, `GET /shows/<id>/episodes?specials=1`, `GET /people/<id>`,
  `GET /people/<id>/castcredits`, `GET /schedule` and `GET /schedule/web` for *Popular today*.
- The web page lists only episodes with an air date of today or earlier. The CLI lists every episode
  TVmaze has, including announced ones (see Limitations).
- TVmaze allows about 20 requests per 10 seconds. The page answers a `429 Too Many Requests` by waiting
  3 seconds and trying once more; the CLI retries up to 3 times with growing pauses.

## Data persistence

- **Web page:** watched episodes, followed series and the sort order are saved in the browser's
  `localStorage`. They stay on that device and browser; there is no account or server. Answers from
  TVmaze are only kept in memory while the page is open.
- **Python CLI:** API responses are cached as JSON files for 24 hours in a `.tvmaze_cache/` folder next to
  the script (excluded by `.gitignore`; set `TVMAZE_CACHE_DIR` to use another folder). File names are
  SHA-256 hashes of the request, so a show name never becomes part of a file path.
- **Why:** the saved data is personal preference data that only matters on one device, and TVmaze is
  the source of truth for show data, so there is nothing else worth storing. The CLI cache avoids
  repeating requests and keeps within the rate limit.

## User interaction

- **Web page:** type a series name, pick a match, browse seasons with the cards or the ← and → keys,
  tick episodes as watched, star a series to follow it, click a cast member to see their other series.
  The address (for example `#show=66&season=2`) can be bookmarked or shared.
- **CLI:** `python tvmaze_episodes.py "big bang theory"` prints every episode as `S01E01  date  title`.

## Setup

**Web page:** open `index.html` in a browser. Nothing to install. If the browser blocks anything
when opened as a file, serve the folder:

```bash
cd 03-tvmaze-api
python3 -m http.server 8000      # then visit http://localhost:8000
```

**CLI** (Python 3.10 or newer; dependencies: `requests`, `urllib3`):

```bash
cd 03-tvmaze-api
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python tvmaze_episodes.py "big bang theory"
```

Configuration: none. No API key is needed. Optional: `TVMAZE_CACHE_DIR` sets the CLI cache folder.

**After editing the script in `index.html`:** the page's Content Security Policy only allows the script
whose SHA-256 hash it lists, so update the hash or the page will not run. This prints the new value
to paste into the `script-src 'sha256-…'` part of the `<meta http-equiv="Content-Security-Policy">` tag:

```bash
python3 -c "import re,hashlib,base64;s=open('index.html',encoding='utf-8').read();print(base64.b64encode(hashlib.sha256(re.search(r'<script>(.*?)</script>',s,re.S).group(1).encode()).digest()).decode())"
```

## Security

TVmaze data is treated as untrusted:

- Everything from the API is inserted with `textContent`, never `innerHTML`. Summaries contain HTML, so
  they are parsed with `DOMParser` (an inert document) and only their plain text is shown.
- Links from the API (TVmaze page, official site) are used only if they are `http(s)` URLs, IMDb ids must
  look like `tt1234567`, and external links open with `rel="noopener noreferrer"`.
- The address (`#show=…`, `#person=…`) is only accepted when the ids are whole numbers.
- Saved `localStorage` data is checked before use, so damaged or edited values cannot break the page.
- A Content Security Policy limits the page to its own script, the TVmaze API and TVmaze images.

## Learning

**From the example to my version.** The basic task was to fetch a show's episodes from the API, which is
what the Python CLI still does. The web page goes further: you can browse seasons, track watched episodes, follow
shows and explore the cast. The biggest
early lesson came from reading the API documentation properly. With `embed[]=` a whole series (seasons, episodes,
cast, next episode) arrives in **one** request instead of one per season. That made the page faster and kept it well
inside TVmaze's rate limit.

**Main challenge: treating API data as untrusted.** I first assumed data from a public API is safe to display. The
security review showed it is not. Episode summaries arrive as HTML, and a link field could in principle contain a
`javascript:` URL that runs code when clicked. I learned to:
- parse summaries into an inert document and show only their text;
- accept only `http(s)` links;
- validate everything read back from `localStorage` and the address bar;
- add a Content Security Policy that only allows the page's own script and TVmaze.

The CSP taught me a practical trade-off. Allowing the inline script by its hash is strict, but every edit to the
script changes the hash, so the README explains how to update it.

**Other things I learned**
- **Asynchronous bugs are real:** if you switch shows quickly, a slow older response could overwrite the newer page.
  A simple "is this still the current request?" check fixed it.
- **Dates:** deciding what counts as "aired" (air date vs. exact timestamp) and showing countdowns in the visitor's local time.
- **Defensive file handling in the CLI:** cache file names were built from the search text, which could escape the
  cache folder on Windows. Hashing the request into the file name removed the problem.
- **Moving a project into a public submission:** the original repository's history showed my personal email address,
  so I copied the files without that history and configured Git to use GitHub's no-reply address.

## Limitations and assistance

- Data coverage varies: older or less-watched shows may lack images, ratings or summaries; the page hides missing fields.
- *Popular today* ranks by TVmaze's popularity score, because TVmaze has no view counts, and uses the US TV schedule plus streaming releases.
- Watched and followed lists do not sync between devices.
- The CLI lists every episode TVmaze has, including announced ones without a date; it has no season filter.
- No automated tests; the page and CLI were tested by hand and in headless Chrome during development (that test script is not included).
- The online version runs on GitHub Pages, which cannot send headers that stop other sites from embedding the page in a frame
  (`frame-ancestors`, `X-Frame-Options`). The risk is low: the page has no login or payments, only local watched/follow lists.
- **AI tools:** I used Claude Code (Anthropic) as a coding assistant. For this submission it reviewed the page and the
  CLI for security issues and bugs, made the fixes, tested both in headless Chrome and a terminal, ran the audits
  and helped rewrite this README. I decided the features and reviewed the audit findings and which to act on.
- **External code:** none copied. The web page uses no libraries; the CLI uses `requests` (see `requirements.txt`).
- **Documentation and best practices the implementation follows** (also good further reading):
  - [TVmaze API documentation](https://www.tvmaze.com/api) (endpoints, `embed`, rate limits, licence)
  - [OWASP XSS Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
  - MDN: [Content Security Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP),
    [DOMParser](https://developer.mozilla.org/en-US/docs/Web/API/DOMParser),
    [textContent](https://developer.mozilla.org/en-US/docs/Web/API/Node/textContent),
    [localStorage](https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage),
    [rel="noopener"](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/rel/noopener)
  - Python: [Requests](https://requests.readthedocs.io/en/latest/),
    [urllib3 `Retry`](https://urllib3.readthedocs.io/en/stable/reference/urllib3.util.html),
    [hashlib](https://docs.python.org/3/library/hashlib.html)

## Data licence

The screenshots contain poster and promo images served by TVmaze; they belong to their respective
rights holders and are shown only to illustrate the page. They are not covered by this repository's MIT licence.


Show and episode data © [TVmaze.com](https://www.tvmaze.com/api), licensed
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The credit stays in the page footer.
