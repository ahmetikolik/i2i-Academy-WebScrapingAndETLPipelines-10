# transform.py
# -------------------------------------------------------
# Transformation layer: Receives raw scraped data, loads
# it into a Pandas DataFrame, cleans every field, and
# stamps each row with an execution timestamp.
# -------------------------------------------------------

import re
import pandas as pd


def _parse_price(raw_price):
    """Remove currency symbols and convert to float. e.g. '£51.77' -> 51.77"""
    if pd.isna(raw_price) or raw_price is None:
        return None
    # Strip everything except digits and dots
    cleaned = re.sub(r"[^\d.]", "", str(raw_price))
    try:
        return float(cleaned)
    except ValueError:
        return None


def _parse_availability(raw_avail):
    """Convert availability text to boolean. 'In stock' -> True"""
    if pd.isna(raw_avail) or raw_avail is None:
        return None
    return "in stock" in str(raw_avail).lower()


def clean_data(raw_books):
    """
    Transform raw scraped data into a clean Pandas DataFrame.

    Parameters
    ----------
    raw_books : list[dict]
        Output from extract.scrape_books()

    Returns
    -------
    pd.DataFrame
        Cleaned DataFrame with columns:
        url, title, price, rating, in_stock, scraped_at
    """
    df = pd.DataFrame(raw_books)
    print(f"[TRANSFORM] Raw DataFrame shape: {df.shape}")

    # --- Clean Price ---
    df["price"] = df["price_raw"].apply(_parse_price)

    # --- Clean Rating (already integer from extract, just validate) ---
    df["rating"] = pd.to_numeric(df["rating_raw"], errors="coerce").astype("Int64")

    # --- Clean Availability ---
    df["in_stock"] = df["availability_raw"].apply(_parse_availability)

    # --- Add execution timestamp ---
    df["scraped_at"] = pd.Timestamp.now()

    # --- Drop raw columns, keep only clean ones ---
    df = df[["url", "title", "price", "rating", "in_stock", "scraped_at"]]

    # --- Handle missing values ---
    # Drop rows where critical fields (url or title) are missing
    before = len(df)
    df = df.dropna(subset=["url", "title"])
    dropped = before - len(df)
    if dropped > 0:
        print(f"[TRANSFORM] Dropped {dropped} rows with missing url/title.")

    # Fill remaining nulls with defaults
    df["price"] = df["price"].fillna(0.0)
    df["rating"] = df["rating"].fillna(0)
    df["in_stock"] = df["in_stock"].fillna(False)

    print(f"[TRANSFORM] Cleaned DataFrame shape: {df.shape}")
    return df
