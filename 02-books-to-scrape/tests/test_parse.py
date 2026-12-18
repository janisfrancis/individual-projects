"""Tests for parsing one book listing. Run with:  python -m pytest tests"""
import sys
from pathlib import Path

from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scraper"))
from scrape import parse_book  # noqa: E402

PAGE = "https://books.toscrape.com/catalogue/category/books/travel_2/index.html"
LISTING = """
<article class="product_pod">
  <div class="image_container"><a href="../../../its-only-the-himalayas_981/index.html">
    <img src="../../../../media/cache/27/a5/27a53d0bb95bdd88288eaf66c9230d7e.jpg" alt="x" class="thumbnail"></a></div>
  <p class="star-rating Two"></p>
  <h3><a href="../../../its-only-the-himalayas_981/index.html" title="It's Only the Himalayas">It's Only the...</a></h3>
  <div class="product_price"><p class="price_color">{price}</p>
  <p class="instock availability"> In stock </p></div>
</article>
"""


def parse(price="£45.17", rating_class="Two"):
    html = LISTING.format(price=price).replace("star-rating Two", f"star-rating {rating_class}")
    article = BeautifulSoup(html, "html.parser").select_one("article.product_pod")
    return parse_book(article, PAGE, "Travel", "2026-01-01T00:00:00+00:00")


def test_parses_all_fields():
    book = parse()
    assert book["title"] == "It's Only the Himalayas"          # full title, not the shortened link text
    assert book["price_gbp"] == 45.17
    assert book["rating"] == 2
    assert book["availability"] == "In stock"
    assert book["category"] == "Travel"
    assert book["product_url"] == "https://books.toscrape.com/catalogue/its-only-the-himalayas_981/index.html"
    assert book["image_url"].startswith("https://books.toscrape.com/media/cache/")


def test_garbled_currency_still_parses():
    assert parse(price="Â£45.17")["price_gbp"] == 45.17       # wrong decoding must not break the price


def test_unknown_rating_is_none():
    assert parse(rating_class="Zero")["rating"] is None


def test_missing_price_raises():
    import pytest
    with pytest.raises(AttributeError):                         # the scraper skips such a listing
        parse(price="n/a")
