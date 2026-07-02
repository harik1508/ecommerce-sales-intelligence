import pandas as pd
import boto3
import io
import os
from dotenv import load_dotenv

script_dir = os.path.dirname(__file__)
dotenv_path = os.path.abspath(os.path.join(script_dir, "..", "..", "config.env"))
load_dotenv(dotenv_path)

BUCKET_NAME = "ecommerce-etl-harish"
S3_PREFIX   = "raw-data/"

s3_client = boto3.client("s3", region_name="ap-south-1")

def read_csv_from_s3(filename):
    """Read a single CSV file from S3 into a DataFrame."""
    key = f"{S3_PREFIX}{filename}"
    response = s3_client.get_object(Bucket=BUCKET_NAME, Key=key)
    content  = response["Body"].read()
    df = pd.read_csv(io.BytesIO(content))
    return df

def extract_all_from_s3():
    """
    Extract stage — reads all raw CSVs from S3.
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
        print(f"  [S3 EXTRACT] Reading {filename} from S3...")
        df = read_csv_from_s3(filename)
        dataframes[table] = df
        print(f"  ✓ {table}: {len(df):,} rows")

    return dataframes


if __name__ == "__main__":
    print("Testing S3 extraction...\n")
    data = extract_all_from_s3()
    print(f"\n✓ Successfully extracted {len(data)} tables from S3")