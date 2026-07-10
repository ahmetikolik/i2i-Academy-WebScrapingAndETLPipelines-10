# extract.py
# -------------------------------------------------------
# Extraction layer: Scrapes book data from the target
# website using requests + BeautifulSoup. Handles
# pagination and returns a list of dictionaries.
# -------------------------------------------------------

import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup
from config import BASE_URL, MAX_PAGES

# Max retries and timeout settings
MAX_RETRIES = 3
REQUEST_TIMEOUT = 30


def _create_session():
    """Create a requests session with automatic retry on failures."""
    session = requests.Session()
    retry_strategy = Retry(
        total=MAX_RETRIES,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session


def _parse_rating(article):
    """Convert word-based star rating (e.g. 'Three') to an integer."""
    rating_map = {
        "One": 1,
        "Two": 2,
        "Three": 3,
        "Four": 4,
        "Five": 5,
    }
    star_tag = article.select_one("p.star-rating")
    if star_tag:
        # The rating is stored as a CSS class like "star-rating Three"
        classes = star_tag.get("class", [])
        for cls in classes:
            if cls in rating_map:
                return rating_map[cls]
    return None


def scrape_books():
    """
    Scrape book listings from books.toscrape.com.

    Returns
    -------
    list[dict]
        Each dict contains: title, price_raw, availability_raw, rating_raw, url
    """
    session = _create_session()
    all_books = []
    page = 1

    while page <= MAX_PAGES:
        # Build the URL for each catalogue page
        if page == 1:
            url = BASE_URL
        else:
            url = BASE_URL + f"catalogue/page-{page}.html"

        print(f"[EXTRACT] Fetching page {page}: {url}")
        response = session.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        articles = soup.select("article.product_pod")

        if not articles:
            print(f"[EXTRACT] No articles found on page {page}, stopping.")
            break

        for article in articles:
            # Title
            title_tag = article.select_one("h3 a")
            title = title_tag["title"] if title_tag else "Unknown"

            # Price (raw string like "£51.77")
            price_tag = article.select_one("p.price_color")
            price_raw = price_tag.get_text(strip=True) if price_tag else None

            # Availability (raw string like "In stock")
            avail_tag = article.select_one("p.instock.availability")
            availability_raw = avail_tag.get_text(strip=True) if avail_tag else None

            # Star rating (word form)
            rating_raw = _parse_rating(article)

            # Detail page URL (used as unique key)
            link = title_tag["href"] if title_tag else ""
            if not link.startswith("http"):
                if link.startswith("catalogue/"):
                    book_url = BASE_URL + link
                else:
                    book_url = BASE_URL + "catalogue/" + link
            else:
                book_url = link

            all_books.append({
                "title": title,
                "price_raw": price_raw,
                "availability_raw": availability_raw,
                "rating_raw": rating_raw,
                "url": book_url,
            })

        page += 1
        # Be polite: small delay between requests
        time.sleep(0.5)

    print(f"[EXTRACT] Total books scraped: {len(all_books)}")
    return all_books
