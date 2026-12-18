# Books to Scrape

![Screenshot](screenshots/app.png)
<!-- TODO: add screenshots/app.png once the app works -->

## Purpose

<!-- TODO: what you built and what it does, 2–3 sentences. -->
Collects every book listed on [books.toscrape.com](https://books.toscrape.com) (a site built
for scraping practice), stores it in a Supabase (PostgreSQL) database and shows it in a small
web interface where you can search, filter and sort the books.

## Data collection

<!-- TODO: confirm once built. -->
- **Source:** books.toscrape.com, 50 catalogue pages of 20 books each (1,000 books).
- **How:** `scraper/scrape.py` downloads each page with `requests` and reads the HTML with
  `BeautifulSoup`: title, price, rating, availability, category and product URL.
- **Politeness:** a short pause between requests, a timeout and a clear User-Agent.

## Data persistence

- **What:** one row per book (title, price, rating, availability, category, URL, scrape time).
- **Where:** a `books` table in a hosted [Supabase](https://supabase.com) PostgreSQL database.
  The table definition is in [`supabase/schema.sql`](supabase/schema.sql).
- **Why:** a hosted database keeps the data in one place that both the scraper and the app can
  reach, and the product URL as a unique key means re-running the scraper updates books instead
  of duplicating them.
- **Access control:**
  - The **scraper** writes with the *secret* key. It bypasses Row Level Security, so it stays in a
    local `.env` file and is never committed or shipped to the app.
  - The **app** reads with the *publishable* key. Row Level Security on the table allows only `SELECT`,
    so this key cannot change or delete data.

## User interaction

<!-- TODO -->
Run the scraper once, then start the app. A browser tab opens with a table of books that you can
search by title, filter by category, rating and price, and sort.

## Setup

Requires Python 3.10 or newer and a free [Supabase](https://supabase.com) account.

**1. Create the database**

1. Create a new Supabase project.
2. Open the **SQL Editor**, paste the contents of [`supabase/schema.sql`](supabase/schema.sql) and run it.

**2. Configure the keys**

```bash
cd 02-books-to-scrape
cp .env.example .env
```

Fill in `.env` from the Supabase dashboard (**Project Settings → API Keys**, and the project URL).
`.env` is excluded by `.gitignore`; only `.env.example` with placeholders is committed.

**3. Install and run**

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python scraper/scrape.py           # fills the books table (about 1–2 minutes)
streamlit run app/app.py           # opens the interface at http://localhost:8501
```

## Learning

<!-- TODO (in your own words): what you learned, one challenge you hit, and how you approached it. -->

## Limitations and assistance

<!-- TODO: incomplete features, known issues. -->
- **AI tools:** <!-- e.g. Claude Code was used to ... -->
- **Tutorials / external code:** <!-- list or "None" -->
