# Books to Scrape

![Screenshot of the Books to Scrape app](screenshots/app.png)

**Live version:** [https://books-to-scrape-janis.streamlit.app](https://books-to-scrape-janis.streamlit.app) (Streamlit Community Cloud, demo mode with the data snapshot).
If the app has been asleep, click **"Yes, get this app back up!"** and wait about a minute.

## Purpose

A Python scraper collects all 1,000 books listed on [books.toscrape.com](https://books.toscrape.com), a site built for
scraping practice, and saves them in a Supabase (PostgreSQL) database. A Streamlit web app reads the database and lets
you search, filter, sort and compare the books.

| Path | What it is |
| --- | --- |
| `scraper/scrape.py` | Downloads the site and saves every book to Supabase |
| `app/app.py` | The Streamlit interface (read-only) |
| `supabase/schema.sql` | Creates the `books` table and its read-only access rules |
| `.env.example` | The settings you need, with placeholder values |

## Data collection

- **Source:** books.toscrape.com (1,000 books, 50 categories). Prices and ratings on that site are made up, and the
  titles and covers belong to its owners; the committed snapshot is for demonstration only.
- **How:** `scrape.py` uses `requests` to download pages and `BeautifulSoup` to read the HTML. It goes through the 50
  categories and all their listing pages (about 80 requests instead of opening 1,000 product pages) and takes title,
  price, star rating, availability, category, product link and cover link.
- **Polite scraping:** a short pause between requests, a timeout, retries, and it never leaves books.toscrape.com.
- **Try without saving:** `python scraper/scrape.py --dry-run`

## Data persistence

- **What:** one row per book (title, price in £, rating 1–5, availability, category, product URL, cover URL, scrape time).
- **Where:** a `books` table in a hosted [Supabase](https://supabase.com) database ([`schema.sql`](supabase/schema.sql)).
- **Why:** one shared place that both the scraper and the app can reach. The product URL is unique, so running the
  scraper again updates books instead of duplicating them.
- **Keys:** the scraper writes with Supabase's *secret* key, which lives only in a local `.env` file that is never
  committed. The app reads with the *publishable* key, and the database only allows it to read.
- **Demo snapshot:** [`data/books_snapshot.csv`](data/books_snapshot.csv) is a copy of one scrape. The app uses it when
  no Supabase settings exist, so anyone can try it without an account.

## User interaction

1. Optional: run the scraper to fill the database. To just look around, skip it: the app opens in demo mode.
2. Start the app with `streamlit run app/app.py` (opens at `http://localhost:8501`).
3. In the sidebar, search by title, pick categories, set a minimum rating and price range, and choose the sort order.
4. The page shows the number of matches, average price and rating, a table with covers and links, and two charts.

## Setup

### Quick try (no account needed)

```bash
git clone https://github.com/janisfrancis/individual-projects.git
cd individual-projects/02-books-to-scrape
python3 -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/app.py
```

Without a `.env` file the app opens in demo mode with the snapshot of 1,000 books.

### With your own Supabase database

Needs Python 3.10 or newer (tested with 3.13) and a free [Supabase](https://supabase.com) account.

1. In Supabase, create a project. In the **SQL Editor**, paste and run [`supabase/schema.sql`](supabase/schema.sql).
2. Copy the settings file: `cp .env.example .env` (Windows: `copy .env.example .env`) and fill in:

   | Setting | Where in the Supabase dashboard |
   | --- | --- |
   | `SUPABASE_URL` | Project Settings → Data API → Project URL |
   | `SUPABASE_PUBLISHABLE_KEY` | Project Settings → API Keys → Publishable key |
   | `SUPABASE_SECRET_KEY` | Project Settings → API Keys → Secret keys |

   **Never commit `.env`**: the secret key can change and delete your data. `.gitignore` already excludes it.
3. Install and run:

   ```bash
   pip install -r requirements.txt     # exact tested versions: requirements-lock.txt
   python scraper/scrape.py            # about 1 minute; ends with "Saved 1000 books to Supabase."
   streamlit run app/app.py
   ```

Tests (optional): `pip install -r requirements-dev.txt` and `python -m pytest tests`.

## Learning

At first I thought the hard part would be the scraping, but the most important lesson was about where to keep data and
keys. I started with a local file, then switched to Supabase because a hosted database is more realistic and was the
course recommendation. That meant handling real secret keys for the first time.

Supabase gives you two keys: a *secret* one that can do everything and a *publishable* one that is safe to show. I made
the table read-only for the publishable key and tested it: reading works, changing or deleting is refused. A review then
showed my app still loaded the secret key from the settings file even though it never used it. Now it only gets what it
needs. My takeaway: not using a secret is not the same as not having access to it.

Other things I ran into: prices first showed up as `Â£51.77` because of a text encoding mistake; going through the
category pages was much faster than opening all 1,000 book pages; and when I followed my own README in a fresh copy,
some library versions I had listed did not install, so I now list the exact versions I tested.

## Limitations and assistance

**Limitations**

- Only the listing data is scraped, not the product pages. All books show as "In stock", so the **In stock only** filter
  currently changes nothing.
- Re-running the scraper adds and updates books but doesn't remove books that disappeared from the site.
- The scraper runs when you start it; there is no schedule.
- You need your own Supabase project to run it end to end. A free project pauses after a while without use; the app then
  falls back to the snapshot and says so.
- Tests are small: they cover parsing one book listing. I also checked the app's filters by hand and with Streamlit's
  test tool, but those checks are not in the repository.

**Assistance**

- **AI:** I used Claude Code (Anthropic). I decided to use Supabase instead of a local file, how the two keys are used,
  that the app is read-only and what the interface offers, and I reviewed the audit findings and chose which to fix.
  Claude Code planned the structure, wrote the scraper, app, schema and tests, set up the Supabase project, ran the
  audits and drafted this README.
- **External code:** none copied; the libraries are in `requirements.txt`. I followed the documentation of
  [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/bs4/doc/),
  [Supabase Row Level Security](https://supabase.com/docs/guides/database/postgres/row-level-security) and
  [Streamlit](https://docs.streamlit.io/).
