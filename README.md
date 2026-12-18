# Individual Projects

Three small data projects, one per folder. Each folder has its own `README.md`
(purpose, data collection, persistence, user interaction, setup, learning, limitations)
and an `AUDIT.md` recording the pre-publication audit.

| # | Project | What it does | Stack | Data stored in |
|---|---------|--------------|-------|----------------|
| 1 | [Momentum Dash replica](01-momentum-dash/) | Chrome extension that replaces the new tab page with a personal dashboard | HTML, CSS, JavaScript (Manifest V3) | `chrome.storage` in the browser |
| 2 | [Books to Scrape](02-books-to-scrape/) | Scrapes book data from books.toscrape.com, stores it in a database and shows it in an interface | Python, Supabase (PostgreSQL), Streamlit | Supabase `books` table |
| 3 | [TVmaze API](03-tvmaze-api/) | Searches TV series and lists aired episodes by season using the public TVmaze API | HTML/JS web page + Python CLI | Browser `localStorage`; 24 h file cache for the CLI |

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
- **Books to Scrape:** `cd 02-books-to-scrape && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`, copy `.env.example` to `.env` with your Supabase keys, then run the scraper and the app (see its README).
- **TVmaze API:** open `03-tvmaze-api/index.html` in a browser, or run `python3 03-tvmaze-api/tvmaze_episodes.py "show name"`.

## Repository practices: references

- [GitHub's `.gitignore` templates](https://github.com/github/gitignore) (basis for the shared `.gitignore`)
- [GitHub: removing sensitive data from a repository](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [Make a README](https://www.makeareadme.com/)

## Licence

Code: [MIT](LICENSE). TVmaze data: CC BY-SA 4.0 (see the TVmaze project).
