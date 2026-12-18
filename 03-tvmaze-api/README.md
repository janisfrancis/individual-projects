# TVmaze API: Episode Finder

![Series page for The Big Bang Theory: header with poster, rating and summary, facts, latest episode and season cards](screenshots/show.png)

Start page with *Popular today*: [screenshots/home.png](screenshots/home.png)

**Live version:** [https://janisfrancis.github.io/individual-projects/03-tvmaze-api/](https://janisfrancis.github.io/individual-projects/03-tvmaze-api/) (GitHub Pages)

I first built this earlier in the course in a separate repository. This folder is a copy of it, without the old commit
history (see Learning).

## Purpose

Search any TV series and see every episode that has aired, grouped by season. There are two parts:

| File | What it is |
| --- | --- |
| `index.html` | The web page: one file with HTML, CSS and JavaScript. The browser talks to TVmaze directly. |
| `tvmaze_episodes.py` | A command-line version in Python that prints all episodes of a show. |

The web page also shows the latest and next episode, season cards, watched tracking, a *Following* list,
*Popular today* and the main cast.

## Data collection

All data comes from the free, public [TVmaze API](https://www.tvmaze.com/api). It needs no API key.

- The page searches shows by name and then loads a show with its seasons, episodes and cast in a single request
  (`/shows/<id>?embed[]=...`). A few extra calls fetch images, people and the daily schedule for *Popular today*.
- The CLI uses the "best match" search and then the same show request.
- If TVmaze says "too many requests", the page waits and tries once more; the CLI retries up to 3 times.

## Data persistence

- **Web page:** watched episodes, followed series and the sort order are saved in the browser's `localStorage`.
  They stay on that device; there is no account or server.
- **CLI:** answers are saved for 24 hours in a `.tvmaze_cache/` folder next to the script (not committed), so repeating a
  search doesn't call the API again.
- **Why:** the saved data is just personal preferences for one device. TVmaze already holds the show data.

## User interaction

- **Web page:** type a series name, pick a match, browse seasons, tick episodes as watched, star a series to follow it
  and click a cast member to see their other series.
- **CLI:** `python tvmaze_episodes.py "big bang theory"` prints every episode as `S01E01  date  title`.

## Setup

**Web page:** open `index.html` in a browser. Nothing to install. If your browser blocks something when opening it as a
file, run `python3 -m http.server 8000` in this folder and visit `http://localhost:8000`.

**CLI** (Python 3.10 or newer):

```bash
cd 03-tvmaze-api
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python tvmaze_episodes.py "big bang theory"
```

No configuration or API key needed. Optional: `TVMAZE_CACHE_DIR` sets another cache folder.

**If you edit the script inside `index.html`:** the page's security rule (Content Security Policy) only allows a script
with a known hash, so the hash in the `<meta http-equiv="Content-Security-Policy">` tag must be updated or the page won't run.
This prints the new hash:

```bash
python3 -c "import re,hashlib,base64;s=open('index.html',encoding='utf-8').read();print(base64.b64encode(hashlib.sha256(re.search(r'<script>(.*?)</script>',s,re.S).group(1).encode()).digest()).decode())"
```

## Learning

The basic task was to fetch a show's episodes, which is what the Python command-line tool does. I then built a web page
on top of it. The most useful thing I learned came from actually reading the API documentation: one request can bring
back a whole show (seasons, episodes and cast together), which made the page faster and kept me well within TVmaze's limits.

My biggest surprise was that I should not trust data from an API just because it is "official". Episode summaries come
as HTML and a link could in theory contain code, so I show only plain text and only accept normal web links. That was
a new way of thinking for me: anything that comes from outside needs to be checked first.

Smaller lessons: if you switch shows quickly, a slow old answer can overwrite the new page, so I added a check that
the answer still belongs to the current search. I also had to decide what "aired" means for an episode.

When I moved this project into the submission, I noticed that the old repository's history showed my personal email
address. So I copied only the files and set Git to use GitHub's no-reply address.

## Limitations and assistance

**Limitations**

- Older or less-watched shows may lack images, ratings or summaries; the page hides what is missing.
- *Popular today* uses TVmaze's popularity score (it has no view counts) and the US schedule plus streaming releases.
- Watched and followed lists don't sync between devices.
- The CLI also lists announced episodes without a date and has no season filter.
- No automated tests in the repository: I tested the page and CLI by hand and in headless Chrome with a script that is not included.
- GitHub Pages can't send headers that stop other sites from embedding the page in a frame. The risk is low, since the
  page has no login or payments.

**Assistance**

- **AI:** I used Claude Code (Anthropic). I decided the features and reviewed the audit findings and which to fix.
  For this submission Claude Code checked the page and CLI for security problems and bugs, made the fixes, tested
  both, ran the audits and helped rewrite this README.
- **External code:** none copied. The page uses no libraries; the CLI uses `requests`. I followed the
  [TVmaze API documentation](https://www.tvmaze.com/api) and the OWASP guide on
  [cross-site scripting](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html).

## Data licence

Show and episode data © [TVmaze.com](https://www.tvmaze.com/api), licensed
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The credit stays in the page footer.

The screenshots contain posters and promo images served by TVmaze. They belong to their rights holders, are shown only
to illustrate the page, and are not covered by this repository's MIT licence.
