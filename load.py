# load.py
# -------------------------------------------------------
# Loading layer: Connects to the Dockerized PostgreSQL,
# creates the target table if it doesn't exist, and
# upserts cleaned data using ON CONFLICT for idempotency.
# -------------------------------------------------------

import psycopg2
from config import DB_CONFIG

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS books (
    url         VARCHAR(500) PRIMARY KEY,
    title       VARCHAR(500) NOT NULL,
    price       NUMERIC(10, 2) NOT NULL,
    rating      INTEGER,
    in_stock    BOOLEAN,
    scraped_at  TIMESTAMP NOT NULL
);
"""

UPSERT_SQL = """
INSERT INTO books (url, title, price, rating, in_stock, scraped_at)
VALUES (%s, %s, %s, %s, %s, %s)
ON CONFLICT (url) DO UPDATE SET
    title      = EXCLUDED.title,
    price      = EXCLUDED.price,
    rating     = EXCLUDED.rating,
    in_stock   = EXCLUDED.in_stock,
    scraped_at = EXCLUDED.scraped_at;
"""


def get_connection():
    """Create and return a new psycopg2 connection."""
    return psycopg2.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        database=DB_CONFIG["database"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
    )


def create_table(conn):
    """Create the books table if it doesn't exist."""
    with conn.cursor() as cur:
        cur.execute(CREATE_TABLE_SQL)
    conn.commit()
    print("[LOAD] Table 'books' is ready.")


def load_dataframe(df):
    """
    Insert or update all rows from the cleaned DataFrame into PostgreSQL.

    Parameters
    ----------
    df : pd.DataFrame
        Must have columns: url, title, price, rating, in_stock, scraped_at

    Returns
    -------
    int
        Number of rows successfully upserted.
    """
    conn = get_connection()
    try:
        create_table(conn)

        inserted = 0
        with conn.cursor() as cur:
            for _, row in df.iterrows():
                cur.execute(UPSERT_SQL, (
                    row["url"],
                    row["title"],
                    float(row["price"]),
                    int(row["rating"]) if row["rating"] is not None else None,
                    bool(row["in_stock"]),
                    row["scraped_at"],
                ))
                inserted += 1

        conn.commit()
        print(f"[LOAD] Successfully upserted {inserted} rows into 'books' table.")
        return inserted

    except Exception as e:
        conn.rollback()
        print(f"[LOAD] ERROR: {e}")
        raise
    finally:
        conn.close()
