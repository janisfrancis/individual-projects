"""Scrape books.toscrape.com into the Supabase `books` table.

Usage:  python scraper/scrape.py            # scrape everything and save it
        python scraper/scrape.py --dry-run  # scrape and print a summary, save nothing
        python scraper/scrape.py --dry-run --export-csv data/books_snapshot.csv
                                            # refresh the offline demo snapshot (no keys needed)

Needs SUPABASE_URL and SUPABASE_SECRET_KEY in a local .env file (see .env.example).

How it works: the home page lists every category. Each category page lists its books
(20 per page, with a "next" link), so walking the categories gives every book together
with its category in about 80 requests, instead of opening 1,000 product pages.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_URL = "https://books.toscrape.com/"
ALLOWED_HOST = "books.toscrape.com"
DELAY_SECONDS = 0.3   # pause between requests, to be polite to the site
TIMEOUT_SECONDS = 15
BATCH_SIZE = 200      # rows per database request
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def make_session() -> requests.Session:
    """A reusable HTTP session that retries on rate limits and server errors."""
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=1,
                  status_forcelist=[429, 500, 502, 503, 504],
                  allowed_methods=["GET"])
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.headers["User-Agent"] = "books-to-scrape-student-project/1.0"
    return session


def get_soup(session: requests.Session, url: str) -> BeautifulSoup:
    """Download one page and parse it. Refuses to leave the practice site."""
    if not url.startswith(BASE_URL):
        raise ValueError(f"Refusing to fetch a URL outside {ALLOWED_HOST}: {url}")
    response = session.get(url, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    if not response.url.startswith(BASE_URL):  # a redirect could lead elsewhere
        raise ValueError(f"Redirected outside {ALLOWED_HOST}: {response.url}")
    response.encoding = "utf-8"  # the site is UTF-8; without this "£" turns into "Â£"
    time.sleep(DELAY_SECONDS)
    return BeautifulSoup(response.text, "html.parser")


def list_categories(session: requests.Session) -> list[tuple[str, str]]:
    """Return (category name, category URL) for every category in the sidebar."""
    soup = get_soup(session, BASE_URL)
    links = soup.select("div.side_categories ul li ul li a")
    return [(a.get_text(strip=True), urljoin(BASE_URL, a["href"])) for a in links]


def parse_book(article, page_url: str, category: str, scraped_at: str) -> dict:
    """Turn one <article class="product_pod"> into a row for the database."""
    link = article.select_one("h3 a")
    price_text = article.select_one("p.price_color").get_text(strip=True)  # e.g. "£51.77"
    price = re.search(r"\d+(?:\.\d+)?", price_text)
    rating_classes = article.select_one("p.star-rating")["class"]
    rating = next((RATINGS[c] for c in rating_classes if c in RATINGS), None)
    image = article.select_one("img.thumbnail")

    return {
        "title": link["title"].strip(),            # the full title; the link text is shortened
        "price_gbp": float(price.group()),        # AttributeError if no number: skipped below
        "rating": rating,
        "availability": article.select_one("p.availability").get_text(strip=True),
        "category": category,
        "product_url": urljoin(page_url, link["href"]),
        "image_url": urljoin(page_url, image["src"]) if image else None,
        "scraped_at": scraped_at,
    }


def scrape_category(session, name: str, url: str, scraped_at: str) -> list[dict]:
    """Follow a category's "next" links and collect all of its books."""
    books = []
    while url:
        soup = get_soup(session, url)
        for article in soup.select("article.product_pod"):
            try:
                books.append(parse_book(article, url, name, scraped_at))
            except (KeyError, TypeError, ValueError, AttributeError) as error:
                # One malformed listing should not stop the whole run
                print(f"  ! skipped a book on {url}: {error}", file=sys.stderr)
        next_link = soup.select_one("li.next a")
        url = urljoin(url, next_link["href"]) if next_link else None
    return books


def save(books: list[dict], url: str, key: str) -> None:
    """Upsert into Supabase. The unique product_url means re-runs update rows, not duplicate them."""
    from supabase import create_client  # imported here so --dry-run works without database setup

    try:
        client = create_client(url, key)
        for start in range(0, len(books), BATCH_SIZE):
            batch = books[start:start + BATCH_SIZE]
            client.table("books").upsert(batch, on_conflict="product_url").execute()
    except Exception as error:
        # Print only the error type and code: full messages can contain response details.
        code = getattr(error, "code", None)
        sys.exit(f"Could not save to Supabase ({type(error).__name__}{f', code {code}' if code else ''}). "
                 "Check SUPABASE_URL and SUPABASE_SECRET_KEY in .env and that schema.sql was run.")
    print(f"Saved {len(books)} books to Supabase.")


def export_csv(books: list[dict], path: Path) -> None:
    """Write the books to a CSV file (used for the offline demo snapshot)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(books[0].keys()))
        writer.writeheader()
        writer.writerows(books)
    print(f"Wrote {len(books)} books to {path}.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="scrape but do not save to Supabase")
    parser.add_argument("--export-csv", metavar="PATH", help="also write the books to a CSV file")
    args = parser.parse_args()

    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
    url, key = os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_SECRET_KEY")
    if not args.dry_run and not (url and key):  # check before spending a minute scraping
        sys.exit("Missing SUPABASE_URL or SUPABASE_SECRET_KEY. Copy .env.example to .env and fill it in.")
    scraped_at = datetime.now(timezone.utc).isoformat()
    session = make_session()

    try:
        categories = list_categories(session)
        print(f"Found {len(categories)} categories.")
        books = []
        for i, (name, category_url) in enumerate(categories, start=1):
            found = scrape_category(session, name, category_url, scraped_at)
            books.extend(found)
            print(f"[{i:>2}/{len(categories)}] {name}: {len(found)} books")
    except (requests.RequestException, ValueError) as error:
        sys.exit(f"Could not download the site: {error}")

    # A book should appear in exactly one category; keep the first if not
    by_url = {}
    for book in books:
        by_url.setdefault(book["product_url"], book)
    unique = list(by_url.values())
    print(f"Scraped {len(unique)} unique books.")
    if not unique:
        sys.exit("No books found: the site layout may have changed. Nothing saved.")

    if args.export_csv:
        export_csv(unique, Path(args.export_csv))

    if args.dry_run:
        print("Dry run: nothing saved to Supabase. Example row:", unique[0])
    else:
        save(unique, url, key)


if __name__ == "__main__":
    main()
