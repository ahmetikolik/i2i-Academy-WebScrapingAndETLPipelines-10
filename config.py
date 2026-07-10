# config.py
# -------------------------------------------------------
# Application configuration: database credentials, target
# URL, and other settings used across the ETL pipeline.
# -------------------------------------------------------

# PostgreSQL connection settings (must match docker-compose.yml)
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 5433,
    "database": "i2i_etl_db",
    "user": "postgres",
    "password": "postgres_secure_pass",
}

# Target website for scraping
BASE_URL = "https://books.toscrape.com/"

# How many catalogue pages to scrape (each page has 20 books)
MAX_PAGES = 3  # 3 pages = ~60 books
