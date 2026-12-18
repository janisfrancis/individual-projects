# Individual Projects

Three small data projects, one per folder. Each folder has its own `README.md`
(purpose, data collection, persistence, user interaction, setup, learning, limitations)
and an `AUDIT.md` recording the pre-publication audit.

| # | Project | What it does | Stack | Data stored in |
|---|---------|--------------|-------|----------------|
| 1 | [Momentum Dash replica](01-momentum-dash/) | Chrome extension that replaces the new tab page with a personal dashboard | HTML, CSS, JavaScript (Manifest V3) | `chrome.storage` in the browser |
| 2 | [Books to Scrape](02-books-to-scrape/) | Scrapes book data from books.toscrape.com, stores it in a database and shows it in an interface | Python, Supabase (PostgreSQL), Streamlit | Supabase `books` table |
| 3 | [TVmaze API](03-tvmaze-api/) | Searches TV series using the public TVmaze API: the web page lists aired episodes by season, the CLI lists all episodes | HTML/JS web page + Python CLI | Browser `localStorage`; 24 h file cache for the CLI |

## Try them online

| Project | Live link | Note |
|---|---|---|
| Momentum Dash | [Preview of the new-tab page](https://janisfrancis.github.io/individual-projects/01-momentum-dash/newtab.html) | As a web page; install it in Chrome for the real new-tab experience |
| Books to Scrape | [https://books-to-scrape-janis.streamlit.app](https://books-to-scrape-janis.streamlit.app) | Streamlit Community Cloud, shows the data snapshot |
| TVmaze API | [Episode Finder](https://janisfrancis.github.io/individual-projects/03-tvmaze-api/) | GitHub Pages |

## Repository layout

```
.
├── README.md               ← this file
├── LICENSE                 ← MIT
├── .gitignore              ← shared exclusions (secrets, caches, generated data)
├── 01-momentum-dash/
│   ├── README.md
│   ├── AUDIT.md
│   └── ...
├── 02-books-to-scrape/
│   ├── README.md
│   ├── AUDIT.md
│   └── ...
└── 03-tvmaze-api/
    ├── README.md
    ├── AUDIT.md
    └── ...
```

## Security principles used across the projects

- **Secrets only where needed.** Only Books to Scrape uses keys (Supabase). They live in a local
  `.env` file that `.gitignore` excludes; the repo contains only `.env.example` with placeholders.
- **Least privilege.** The Books to Scrape app reads with the publishable key, and Row Level Security
  allows it only to read. The secret key that can write is used only by the scraper on your machine.
- **No keys for the rest.** The extension stores data in the browser, and TVmaze needs no API key.
- **Generated data is not committed.** Caches and local files are excluded in `.gitignore`.
- **Each project was audited before publication** using the course audit prompt; findings,
  fixes and the re-check are recorded in each project's `AUDIT.md`.

## Quick start

Each project's README has full setup steps. In short:

- **Momentum Dash:** `chrome://extensions` → enable Developer mode → *Load unpacked* → select `01-momentum-dash/`.
- **Books to Scrape:** `cd 02-books-to-scrape && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`, then `streamlit run app/app.py`. Without a `.env` it opens in demo mode with a snapshot of the data; with your own Supabase keys it reads the live database (see its README).
- **TVmaze API:** open `03-tvmaze-api/index.html` in a browser, or for the CLI: `pip install -r 03-tvmaze-api/requirements.txt`, then `python3 03-tvmaze-api/tvmaze_episodes.py "show name"` (see its README for a virtual environment).

## Use of AI

I used Claude Code (Anthropic) throughout: to plan the structure, write and test most of the code, run the audits
and draft the documentation. Each project's README says what it did. My part was deciding what to build and how,
for example Supabase instead of a local file, which key the app may use, and what to leave out. I also reviewed
every audit finding and decided which needed action.

What surprised me was how much of the work was *not* writing code. It was choosing the scope, checking that the
README told the truth about the code, and making sure nothing private ended up in a public repository. The AI
moved fast, but several real problems only showed up because something was checked rather than assumed:
- the app could see a secret key it never needed;
- a README promised privacy the code did not enforce;
- library versions that did not actually install;
- my personal email address in an older repository's history.

Working with several AI agents in parallel, each building or auditing one project, showed me that the human role
shifts. Less typing, more deciding what "done" and "safe" mean, then checking that it is true.

## Repository practices: references

- [GitHub's `.gitignore` templates](https://github.com/github/gitignore) (basis for the shared `.gitignore`)
- [GitHub: removing sensitive data from a repository](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [Make a README](https://www.makeareadme.com/)

## Licence

Code: [MIT](LICENSE). TVmaze data: CC BY-SA 4.0 (see the TVmaze project).
