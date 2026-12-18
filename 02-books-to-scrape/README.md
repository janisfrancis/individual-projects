# Books to Scrape

![Screenshot of the Books to Scrape app](screenshots/app.png)

**Live version:** [https://books-to-scrape-janis.streamlit.app](https://books-to-scrape-janis.streamlit.app) (Streamlit Community Cloud, demo mode with the data snapshot).
If it has not been visited for a while, Streamlit puts it to sleep: click **"Yes, get this app back up!"** and wait about a minute.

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

- **Source:** books.toscrape.com: 1,000 books in 50 categories. It is a sandbox built for scraping practice;
  the prices and ratings are made up, and the titles and cover images shown in the app come from that site.
  That content belongs to its owners; the committed snapshot is included for demonstration only.
- **How:** `scraper/scrape.py` uses `requests` to download pages and `BeautifulSoup` to read the HTML.
  1. The home page sidebar lists all 50 categories.
  2. For each category it reads every listing page (20 books per page) and follows the **next** link.
  3. From each book it takes title, price, star rating, availability, category, product link and cover image link.

  Walking the categories gives each book's category in about 80 requests. Opening every product page would take 1,000.
- **Being a polite scraper:** 0.3 s pause between requests, 15 s timeout, up to 3 retries with back-off,
  a descriptive User-Agent, and it refuses to fetch (or be redirected to) any URL outside books.toscrape.com.
- **Robustness:** one malformed listing is skipped with a warning instead of stopping the run.
  Pages are decoded as UTF-8 so `£` is not garbled. If the site cannot be downloaded or no books are
  found, the scraper stops without saving anything.
- **Try it without saving:** `python scraper/scrape.py --dry-run` scrapes and prints a summary only.

## Data persistence

- **What:** one row per book (title, price in £, star rating 1–5, availability, category, product URL,
  cover image URL, time of the scrape).
- **Where:** a `books` table in a hosted [Supabase](https://supabase.com) PostgreSQL database.
  The table definition is in [`supabase/schema.sql`](supabase/schema.sql).
- **Why:** a hosted database keeps the data in one place that both the scraper and the app can
  reach, and the product URL as a unique key means re-running the scraper updates books instead
  of duplicating them.
- **Access control:**
  - The **scraper** writes with the *secret* key. It bypasses Row Level Security, so it stays in a
    local `.env` file and is never committed or shipped to the app.
  - The **app** reads with the *publishable* key. Row Level Security on the table allows only `SELECT`,
    and write privileges are revoked, so this key cannot change or delete data. The app takes only
    `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` from `.env`, never the secret key.
- **Demo snapshot:** [`data/books_snapshot.csv`](data/books_snapshot.csv) is a copy of one scrape (1,000 books,
  public practice-site data, no secrets). The app uses it only when no Supabase settings exist, so anyone can try
  the interface without an account. Refresh it with `python scraper/scrape.py --dry-run --export-csv data/books_snapshot.csv`.

## User interaction

1. Run the scraper once to fill the database (and again any time to refresh it). To just look around, skip this:
   without Supabase settings the app opens in demo mode with the snapshot.
2. Start the app with `streamlit run app/app.py`. It opens in the browser at `http://localhost:8501`.
3. In the sidebar, search by title, pick categories, set a minimum rating and a price range, show only books
   in stock, and choose the sort order.
4. The page shows the number of matching books, average price and rating, a table with covers and a link to
   each book, and two charts (books per rating, average price per category).

## Setup

### Quick try (about 2 minutes, no account needed)

```bash
git clone https://github.com/janisfrancis/individual-projects.git
cd individual-projects/02-books-to-scrape
python3 -m venv .venv && source .venv/bin/activate    # Windows: python -m venv .venv, then .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/app.py
```

Without a `.env` file, the app opens in **demo mode** with the committed snapshot of 1,000 books. You can also
run the scraper without any keys: `python scraper/scrape.py --dry-run`.

### Full setup with the Supabase database

Requires Python 3.10 or newer (tested with Python 3.13), Git, an internet connection and a free [Supabase](https://supabase.com) account.
Dependencies (in `requirements.txt`): `requests`, `beautifulsoup4`, `supabase`, `python-dotenv`, `streamlit`, `pandas`.

**1. Get the code**

```bash
git clone https://github.com/janisfrancis/individual-projects.git
cd individual-projects/02-books-to-scrape
```

**2. Create the database**

1. In the Supabase dashboard, create a new project (any name and region; the free plan is enough).
2. Open **SQL Editor**, paste the whole of [`supabase/schema.sql`](supabase/schema.sql) and click **Run**.
   This creates the empty `books` table and its read-only access rules. Running it again is safe.

**3. Configure the keys**

```bash
cp .env.example .env               # Windows: copy .env.example .env
```

Open `.env` in an editor and replace the three placeholder values:

| Setting | Where to find it in the Supabase dashboard |
| --- | --- |
| `SUPABASE_URL` | **Project Settings → Data API → Project URL** (looks like `https://abcd1234.supabase.co`) |
| `SUPABASE_PUBLISHABLE_KEY` | **Project Settings → API Keys → Publishable key** (`sb_publishable_…`) |
| `SUPABASE_SECRET_KEY` | **Project Settings → API Keys → Secret keys** (`sb_secret_…`; create one if the list is empty) |

Older projects that only show the legacy keys can use the `anon` key as the publishable key and the
`service_role` key as the secret key.

**Never commit `.env`.** It holds the secret key, which can write to and delete from your database.
The repository's `.gitignore` excludes it; only `.env.example` with placeholders is committed.

**4. Install the dependencies**

```bash
python3 -m venv .venv                # Windows: python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# optional, Python 3.13: exact tested versions -> pip install -r requirements-lock.txt
```

**5. Fill the database, then start the app**

```bash
python scraper/scrape.py --dry-run # optional: scrape without saving, no keys needed
python scraper/scrape.py           # about 1 minute; ends with "Saved 1000 books to Supabase."
streamlit run app/app.py           # opens the interface at http://localhost:8501
```

If Streamlit asks for an email address the first time, press Enter to skip. Stop the app with Ctrl+C.

**Run the tests (optional):**

```bash
pip install -r requirements-dev.txt   # includes requirements.txt
python -m pytest tests
```

## Learning

**From the example to my version.** The assignment was "collect, store, present". The real work was in the decisions
between those three words. Where should the data live? I first planned a local SQLite file: no keys, and easy to
reproduce. I switched to Supabase because a hosted database is the realistic setup and was the course's
recommendation. That meant handling real credentials safely, which became the most instructive part of the project.

**Main challenge: keys and least privilege.** Supabase gives two kinds of keys. The *secret* key bypasses all access
rules; the *publishable* key is meant to be public. I set up the table so the publishable key can only read (Row Level
Security with a `SELECT`-only policy, plus revoking write rights as a second layer). Only the scraper, on my machine,
uses the secret key. I tested this: with the publishable key, insert, update and delete are all refused. A code
review then found that the app still loaded the *whole* `.env` file into its environment, secret key included, even
though it never used it. Now it reads only the two values it needs. Lesson: "not using" a secret is not the same as
"not having access to" it.

**Other barriers and what I learned**
- **Encoding:** prices first appeared as `Â£51.77`. The page is UTF-8 but was decoded with the wrong character set.
  Setting the encoding explicitly fixed it, and a test now covers it.
- **Efficient scraping:** each book's category is only on its product page (1,000 requests). Walking the 50
  category pages instead gives the same data in about 80 requests, with a pause between them to be polite to the site.
- **Re-runs:** the product URL is unique and the scraper *upserts*, so running it twice updates rows instead of duplicating them.
- **Platform limits:** Supabase returns at most 1,000 rows per request, so the app reads page by page.
- **Tooling surprise:** the Supabase command line shows the secret key masked. Copying that output produced a
  broken key. I learned to check that a value is the real thing without ever printing it.
- **Reproducibility:** following my own README in a fresh copy showed that the minimum library versions I had
  listed did not actually work. A dependency scan (`pip-audit`) also found a known vulnerability in the test tool.
  Both were fixed, and the exact tested versions are now recorded.

## Limitations and assistance

- **Listing data only:** the exact stock count and the book description are only on each product page,
  which the scraper does not open. All 1,000 books are listed as "In stock", so the **In stock only**
  filter currently changes nothing; it is kept in case the site's stock data changes.
- **No deletions:** re-running the scraper adds and updates books but does not remove a book that has
  disappeared from the site.
- **Site quirk:** books.toscrape.com has categories called "Add a comment" and "Default". They are kept as the site lists them.
- **No schedule:** the scraper runs when you start it; there is no automatic refresh.
- **Needs your own Supabase project** to run end to end (the free plan is enough). The online version runs in demo mode.
- **Free Supabase projects pause after a period without use.** The app then falls back to the snapshot and says so, instead of failing.
- **Tests are small:** `tests/test_parse.py` covers parsing one book listing (fields, garbled `£`, unknown rating,
  missing price). The app itself was checked with Streamlit's `AppTest` (every filter and sort order, no-match
  searches, an empty table, missing or wrong keys) and by hand; those checks are not part of the repository.
- **AI tools:** I used Claude Code (Anthropic) as a coding assistant. I made the design decisions (Supabase instead of
  SQLite, key separation, read-only app, the interface), and reviewed the audit findings and which to act on. Claude
  Code planned the structure, wrote and reviewed the scraper, app, schema and tests, set up the Supabase project, ran
  the audits and drafted this README.
- **External code:** none copied. The libraries used are listed in `requirements.txt`.
- **Documentation and best practices the implementation follows** (also good further reading):
  - [Beautiful Soup documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/),
    [Requests](https://requests.readthedocs.io/en/latest/),
    [urllib3 `Retry`](https://urllib3.readthedocs.io/en/stable/reference/urllib3.util.html)
  - Supabase: [Row Level Security](https://supabase.com/docs/guides/database/postgres/row-level-security),
    [API keys](https://supabase.com/docs/guides/api/api-keys),
    [Python client](https://supabase.com/docs/reference/python/introduction)
  - PostgreSQL: [`INSERT … ON CONFLICT` (upsert)](https://www.postgresql.org/docs/current/sql-insert.html)
  - Streamlit: [Caching](https://docs.streamlit.io/develop/concepts/architecture/caching),
    [App testing (`AppTest`)](https://docs.streamlit.io/develop/api-reference/app-testing)
  - [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html),
    [pip-audit](https://github.com/pypa/pip-audit)
  - [books.toscrape.com](https://books.toscrape.com/), the practice site itself
