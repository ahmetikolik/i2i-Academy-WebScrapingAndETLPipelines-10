# main.py
# -------------------------------------------------------
# ETL Pipeline Orchestrator
# Runs the full Extract -> Transform -> Load workflow
# and prints an execution summary at the end.
# -------------------------------------------------------

from extract import scrape_books
from transform import clean_data
from load import load_dataframe


def run_pipeline():
    """Execute the complete ETL pipeline with logging."""
    print("=" * 60)
    print("  ETL Pipeline - Web Scraping & Data Loading")
    print("=" * 60)

    # --- STEP 1: Extract ---
    print("\n--- STEP 1: EXTRACTION ---")
    raw_data = scrape_books()

    # --- STEP 2: Transform ---
    print("\n--- STEP 2: TRANSFORMATION ---")
    cleaned_df = clean_data(raw_data)

    # --- STEP 3: Load ---
    print("\n--- STEP 3: LOADING ---")
    rows_loaded = load_dataframe(cleaned_df)

    # --- SUMMARY ---
    print("\n" + "=" * 60)
    print("  EXECUTION SUMMARY")
    print("=" * 60)
    print(f"  Rows Scraped (Extract) : {len(raw_data)}")
    print(f"  Rows Cleaned (Transform): {len(cleaned_df)}")
    print(f"  Rows Loaded (Load)      : {rows_loaded}")
    print("=" * 60)
    print("  Pipeline completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    run_pipeline()
