import pandas as pd
import os
from dotenv import load_dotenv

script_dir = os.path.dirname(__file__)
dotenv_path = os.path.abspath(os.path.join(script_dir, "..", "..", "config.env"))
load_dotenv(dotenv_path)

DATA_FOLDER = os.getenv("DATA_FOLDER")
if not DATA_FOLDER:
    raise RuntimeError(
        f"Missing required environment variable 'DATA_FOLDER'. "
        f"Ensure '{dotenv_path}' exists and contains DATA_FOLDER."
    )

def extract_all():
    """
    Extract stage — reads all raw CSVs into pandas DataFrames.
    Returns a dictionary of {table_name: dataframe}
    """
    files = {
        "customers":            "olist_customers_dataset.csv",
        "products":             "olist_products_dataset.csv",
        "sellers":              "olist_sellers_dataset.csv",
        "category_translation": "product_category_name_translation.csv",
        "orders":               "olist_orders_dataset.csv",
        "order_items":          "olist_order_items_dataset.csv",
        "order_payments":       "olist_order_payments_dataset.csv",
        "order_reviews":        "olist_order_reviews_dataset.csv",
    }

    dataframes = {}

    for table, filename in files.items():
        path = f"{DATA_FOLDER}/{filename}"
        df = pd.read_csv(path)
        dataframes[table] = df
        print(f"  [EXTRACT] {table}: {len(df):,} rows loaded")

    return dataframes


if __name__ == "__main__":
    print("Running extraction...\n")
    data = extract_all()
    print(f"\nExtraction complete. {len(data)} tables extracted.")