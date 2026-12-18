"""Streamlit interface for the scraped books.

Usage:  streamlit run app/app.py

Reads the Supabase `books` table with the publishable key (read-only through Row Level
Security). Only SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY are taken from .env; the secret
key is never put into this app's environment.

Without a .env, the app shows the committed snapshot in data/books_snapshot.csv instead,
so it can be tried without a Supabase account.
"""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import dotenv_values

# Take only the two public settings from .env (real environment variables win)
_env_file = dotenv_values(Path(__file__).resolve().parent.parent / ".env")
SUPABASE_URL = os.getenv("SUPABASE_URL") or _env_file.get("SUPABASE_URL")
SUPABASE_PUBLISHABLE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY") or _env_file.get("SUPABASE_PUBLISHABLE_KEY")
del _env_file

SNAPSHOT = Path(__file__).resolve().parent.parent / "data" / "books_snapshot.csv"
PAGE_SIZE = 1000  # Supabase returns at most 1,000 rows per request by default

st.set_page_config(page_title="Books to Scrape", page_icon="📚", layout="wide")


@st.cache_data(ttl=600, show_spinner="Loading books from Supabase…")
def load_books() -> pd.DataFrame:
    """Fetch every book, page by page. Cached for 10 minutes."""
    from supabase import create_client

    client = create_client(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY)
    rows, start = [], 0
    while True:
        page = (client.table("books")
                .select("title, price_gbp, rating, availability, category, product_url, image_url, scraped_at")
                .order("id")
                .range(start, start + PAGE_SIZE - 1)
                .execute().data)
        if not page:  # stop on an empty page, so a lower server row limit cannot skip rows
            break
        rows.extend(page)
        start += len(page)
    return pd.DataFrame(rows)


st.title("📚 Books to Scrape")
st.caption("Data scraped from books.toscrape.com, a site built for scraping practice. Prices are fictional.")

def load_snapshot(reason: str) -> pd.DataFrame:
    """Demo mode: show the committed snapshot instead of the live database."""
    if not SNAPSHOT.exists():
        st.error("No data available: Supabase is not configured or not reachable, and "
                 "`data/books_snapshot.csv` is missing. See the README for setup.")
        st.stop()
    st.info(f"**Demo mode:** {reason} This page shows the saved snapshot in `data/books_snapshot.csv` "
            "(1,000 books from one scrape).")
    return pd.read_csv(SNAPSHOT)


if not SUPABASE_URL or not SUPABASE_PUBLISHABLE_KEY:
    books = load_snapshot("no Supabase settings are configured (a local `.env` or the app's secrets).")
else:
    try:
        books = load_books()
    except Exception:
        # e.g. a wrong key, or a free Supabase project that was paused; details are not shown
        books = load_snapshot("the live Supabase database could not be reached.")

if books.empty:
    st.info("The database is empty. Run `python scraper/scrape.py` first.")
    st.stop()

books["in_stock"] = books["availability"].str.contains("In stock", case=False, na=False)

# ---------- Filters ----------
with st.sidebar:
    st.header("Filter")
    query = st.text_input("Search title")
    categories = st.multiselect("Category", sorted(books["category"].dropna().unique()))
    min_rating = st.slider("Minimum rating", 1, 5, 1)
    low, high = float(books["price_gbp"].min()), float(books["price_gbp"].max())
    # A slider needs two different ends; with one price there is nothing to choose
    price_range = st.slider("Price (£)", low, high, (low, high)) if low < high else (low, high)
    in_stock_only = st.checkbox("In stock only")
    sort_by = st.selectbox("Sort by", ["Title", "Price: low to high", "Price: high to low", "Rating"])

view = books[
    books["title"].str.contains(query, case=False, regex=False, na=False)
    & ((books["rating"] >= min_rating) | (min_rating == 1))  # at 1, keep books without a rating too
    & books["price_gbp"].between(*price_range)
]
if categories:
    view = view[view["category"].isin(categories)]
if in_stock_only:
    view = view[view["in_stock"]]

sort_options = {
    "Title": ("title", True),
    "Price: low to high": ("price_gbp", True),
    "Price: high to low": ("price_gbp", False),
    "Rating": ("rating", False),
}
column, ascending = sort_options[sort_by]
if column == "title":
    view = view.sort_values("title", key=lambda s: s.str.lower())  # ignore upper/lower case
else:
    view = view.sort_values([column, "title"], ascending=[ascending, True])  # ties by title

# ---------- Summary ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric(f"Books shown (of {len(books):,})", f"{len(view):,}")
c2.metric("Average price", f"£{view['price_gbp'].mean():.2f}" if len(view) else "–")
c3.metric("Average rating", f"{view['rating'].mean():.1f} ★" if len(view) else "–")
c4.metric("Categories", view["category"].nunique())

# ---------- Table ----------
st.dataframe(
    view[["image_url", "title", "category", "price_gbp", "rating", "availability", "product_url"]],
    hide_index=True,
    width="stretch",
    height=520,
    column_config={
        "image_url": st.column_config.ImageColumn("Cover", width="small"),
        "title": st.column_config.TextColumn("Title", width="large"),
        "category": "Category",
        "price_gbp": st.column_config.NumberColumn("Price", format="£%.2f"),
        "rating": st.column_config.NumberColumn("Rating", format="%d ★"),
        "availability": "Availability",
        "product_url": st.column_config.LinkColumn("Link", display_text="Open"),
    },
)

# ---------- Charts ----------
if len(view):
    left, right = st.columns(2)
    with left:
        st.subheader("Books per rating")
        st.bar_chart(view["rating"].value_counts().sort_index().rename("Books"))
    with right:
        st.subheader("Average price by category (top 10)")
        top = (view.groupby("category")["price_gbp"].mean()
               .sort_values(ascending=False).head(10).rename("Average price (£)"))
        st.bar_chart(top, horizontal=True, sort=False)  # keep the highest price first

last_scrape = pd.to_datetime(books["scraped_at"]).max()
st.caption(f"Last scraped: {last_scrape:%Y-%m-%d %H:%M} UTC")
