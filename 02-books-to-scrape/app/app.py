"""Streamlit interface for the scraped books.

Usage:  streamlit run app/app.py

Reads the Supabase `books` table with the publishable key (read-only through Row Level
Security). The secret key is never loaded here.
"""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

PAGE_SIZE = 1000  # Supabase returns at most 1,000 rows per request

st.set_page_config(page_title="Books to Scrape", page_icon="📚", layout="wide")


@st.cache_data(ttl=600, show_spinner="Loading books from Supabase…")
def load_books() -> pd.DataFrame:
    """Fetch every book, page by page. Cached for 10 minutes."""
    from supabase import create_client

    client = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_PUBLISHABLE_KEY"])
    rows, start = [], 0
    while True:
        page = (client.table("books")
                .select("title, price_gbp, rating, availability, category, product_url, image_url, scraped_at")
                .order("id")
                .range(start, start + PAGE_SIZE - 1)
                .execute().data)
        rows.extend(page)
        if len(page) < PAGE_SIZE:
            break
        start += PAGE_SIZE
    return pd.DataFrame(rows)


st.title("📚 Books to Scrape")
st.caption("Data scraped from books.toscrape.com, a site built for scraping practice. Prices are fictional.")

if not os.getenv("SUPABASE_URL") or not os.getenv("SUPABASE_PUBLISHABLE_KEY"):
    st.error("Missing configuration. Copy `.env.example` to `.env` and fill in "
             "`SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY`, then restart the app.")
    st.stop()

try:
    books = load_books()
except Exception:
    # Show a generic message; details could include internal URLs
    st.error("Could not load books from Supabase. Check the URL and key in `.env` "
             "and that the table was created with `supabase/schema.sql`.")
    st.stop()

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
    price_range = st.slider("Price (£)", low, high, (low, high))
    in_stock_only = st.checkbox("In stock only")
    sort_by = st.selectbox("Sort by", ["Title", "Price: low to high", "Price: high to low", "Rating"])

view = books[
    books["title"].str.contains(query, case=False, regex=False, na=False)
    & (books["rating"] >= min_rating)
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
view = view.sort_values(column, ascending=ascending)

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
        st.bar_chart(top, horizontal=True)

last_scrape = pd.to_datetime(books["scraped_at"]).max()
st.caption(f"Last scraped: {last_scrape:%Y-%m-%d %H:%M} UTC")
