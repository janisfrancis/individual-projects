# Books to Scrape

![Screenshot](screenshots/app.png)
<!-- TODO: add screenshots/app.png once the app works -->

## Purpose

<!-- TODO: what you built and what it does, 2–3 sentences. -->
Collects every book listed on [books.toscrape.com](https://books.toscrape.com) (a site built
for scraping practice), stores it in a SQLite database and shows it in a small web interface
where you can search, filter and sort the books.

## Data collection

<!-- TODO: confirm once built. -->
- **Source:** books.toscrape.com, 50 catalogue pages of 20 books each (1,000 books).
- **How:** `scraper/scrape.py` downloads each page with `requests` and reads the HTML with
  `BeautifulSoup`: title, price, rating, availability, category and product URL.
- **Politeness:** a short pause between requests, a timeout and a clear User-Agent.

## Data persistence

- **What:** one row per book (title, price, rating, availability, category, URL, scrape time).
- **Where:** a local SQLite file, `data/books.db`, created by the scraper.
- **Why:** SQLite is a real SQL database in a single file. It needs no server, no account and no
  credentials, so anyone can reproduce the project. The file is generated, so it is not committed
  (see `.gitignore`); running the scraper rebuilds it.

## User interaction

<!-- TODO -->
Run the scraper once, then start the app. A browser tab opens with a table of books that you can
search by title, filter by category, rating and price, and sort.

## Setup

Requires Python 3.10 or newer.

```bash
cd 02-books-to-scrape
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python scraper/scrape.py           # builds data/books.db (about 1–2 minutes)
streamlit run app/app.py           # opens the interface at http://localhost:8501
```

Configuration: none. No API keys or environment variables are needed.

## Learning

<!-- TODO (in your own words): what you learned, one challenge you hit, and how you approached it. -->

## Limitations and assistance

<!-- TODO: incomplete features, known issues. -->
- **AI tools:** <!-- e.g. Claude Code was used to ... -->
- **Tutorials / external code:** <!-- list or "None" -->
