# Individual Projects

Three small data projects, one per folder. Each folder has its own `README.md`
(purpose, data collection, persistence, user interaction, setup, learning, limitations)
and an `AUDIT.md` recording the pre-publication audit.

| # | Project | What it does | Stack | Data stored in |
|---|---------|--------------|-------|----------------|
| 1 | [Momentum Dash replica](01-momentum-dash/) | Chrome extension that replaces the new tab page with a personal dashboard | HTML, CSS, JavaScript (Manifest V3) | `chrome.storage` in the browser |
| 2 | [Books to Scrape](02-books-to-scrape/) | Scrapes book data from books.toscrape.com, stores it in a database and shows it in an interface | Python, SQLite, Streamlit | Local SQLite file (rebuilt by the scraper) |
| 3 | [TVmaze API](03-tvmaze-api/) | Searches TV series and lists aired episodes by season using the public TVmaze API | HTML/JS web page + Python CLI | Browser `localStorage`; 24 h file cache for the CLI |

## Repository layout

```
.
├── README.md               ← this file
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

- **No secrets needed to run anything.** All three projects use data sources that require no
  API key (books.toscrape.com, TVmaze, local browser storage), so there are no credentials to leak.
- **Generated data is not committed.** Databases and caches are rebuilt locally and excluded in `.gitignore`.
- **Each project was audited before publication** using the course audit prompt; findings,
  fixes and the re-check are recorded in each project's `AUDIT.md`.

## Quick start

Each project's README has full setup steps. In short:

- **Momentum Dash:** `chrome://extensions` → enable Developer mode → *Load unpacked* → select `01-momentum-dash/`.
- **Books to Scrape:** `cd 02-books-to-scrape && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`, then run the scraper and the app (see its README).
- **TVmaze API:** open `03-tvmaze-api/index.html` in a browser, or run `python3 03-tvmaze-api/tvmaze_episodes.py "show name"`.
