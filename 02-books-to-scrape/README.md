# Books to Scrape

![Screenshot of the Books to Scrape app](screenshots/app.png)

## Purpose

A Python scraper collects all 1,000 books listed on [books.toscrape.com](https://books.toscrape.com),
a site built for scraping practice, and stores them in a Supabase (PostgreSQL) database. A Streamlit
web app reads the database and lets you search, filter, sort and compare the books.

| Path | What it is |
| --- | --- |
| `scraper/scrape.py` | Downloads and parses the site, then saves every book to Supabase. |
| `app/app.py` | The Streamlit interface (read-only). |
| `supabase/schema.sql` | Creates the `books` table, an index and the read-only access rules. |
| `.env.example` | The settings you need, with placeholder values. |

## Data collection

- **Source:** books.toscrape.com: 1,000 books in 50 categories. The prices and ratings are made up by the site.
- **How:** `scraper/scrape.py` uses `requests` to download pages and `BeautifulSoup` to read the HTML.
  1. The home page sidebar lists all 50 categories.
  2. For each category it reads every listing page (20 books per page) and follows the **next** link.
  3. From each book it takes title, price, star rating, availability, category, product link and cover image link.

  Walking the categories gives each book's category in about 70 requests. Opening every product page would take 1,000.
- **Being a polite scraper:** 0.3 s pause between requests, 15 s timeout, up to 3 retries with back-off,
  a descriptive User-Agent, and it refuses to fetch any URL outside books.toscrape.com.
- **Robustness:** one malformed listing is skipped with a warning instead of stopping the run.
  Pages are decoded as UTF-8 so `£` is not garbled.
- **Try it without saving:** `python scraper/scrape.py --dry-run` scrapes and prints a summary only.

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

1. Run the scraper once to fill the database (and again any time to refresh it).
2. Start the app with `streamlit run app/app.py`. It opens in the browser at `http://localhost:8501`.
3. In the sidebar, search by title, pick categories, set a minimum rating and a price range, show only books
   in stock, and choose the sort order.
4. The page shows the number of matching books, average price and rating, a table with covers and a link to
   each book, and two charts (books per rating, average price per category).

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

python scraper/scrape.py           # fills the books table (about 1 minute)
streamlit run app/app.py           # opens the interface at http://localhost:8501
```

## Learning

<!-- TODO: write 3–5 sentences in your own words. Real challenges from building this you could pick from:
  - Prices showed as "Â£51.77" until the page was decoded as UTF-8.
  - Getting each book's category cheaply: walking category pages (~70 requests) instead of 1,000 product pages.
  - Supabase keys: why the secret key stays in the scraper and the app only gets a read-only key (Row Level Security).
  - Supabase returns at most 1,000 rows per request, so the app reads page by page.
  - Re-running the scraper without duplicates: product_url is unique and the scraper upserts.
-->

## Limitations and assistance

- **Listing data only:** the exact stock count and the book description are only on each product page,
  which the scraper does not open.
- **Site quirk:** books.toscrape.com has categories called "Add a comment" and "Default". They are kept as the site lists them.
- **No schedule:** the scraper runs when you start it; there is no automatic refresh.
- **Needs your own Supabase project** to run end to end (the free plan is enough). The app is not deployed online.
- **No automated test suite:** the app was checked with Streamlit's `AppTest` (search, category and rating filters) and by hand.
- **AI tools:** Claude Code (Anthropic) was used to plan the structure, write and review the scraper, app and schema,
  and run the security audit. <!-- TODO: adjust to describe your own part honestly -->
- **Tutorials / external code:** <!-- TODO: e.g. course material, BeautifulSoup and Streamlit documentation, or "None" -->
