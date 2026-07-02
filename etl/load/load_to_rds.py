import os
import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
from dotenv import load_dotenv
import sys

load_dotenv(".env")

RDS_HOST = os.getenv("RDS_HOST")
RDS_USER = os.getenv("RDS_USER")
RDS_PWD  = quote_plus(os.getenv("RDS_PASSWORD"))
RDS_DB   = os.getenv("RDS_DB")

sys.path.append(os.path.abspath("."))
from etl.extract.extract_s3 import extract_all_from_s3
from etl.transform.transform import transform_all

def load_to_rds(dataframes):
    engine = create_engine(
        f"mysql+pymysql://{RDS_USER}:{RDS_PWD}@{RDS_HOST}/{RDS_DB}"
    )

    load_order = [
        "customers",
        "products",
        "sellers",
        "category_translation",
        "orders",
        "order_items",
        "order_payments",
        "order_reviews",
    ]

    with engine.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        conn.commit()

    for table in load_order:
        if table not in dataframes:
            print(f"  [SKIP] {table} not found")
            continue

        df = dataframes[table]
        df.to_sql(
            name=f"clean_{table}",
            con=engine,
            if_exists="replace",
            index=False,
            chunksize=1000
        )
        print(f"  [RDS LOAD] clean_{table}: {len(df):,} rows written ✓")

    with engine.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        conn.commit()

    print("\n All tables loaded into RDS successfully!")

if __name__ == "__main__":
    print("=" * 50)
    print("LOADING DATA TO AWS RDS")
    print("=" * 50)

    print("\n[1] Extracting from S3...")
    raw = extract_all_from_s3()

    print("\n[2] Transforming...")
    cleaned = transform_all(raw)

    print("\n[3] Loading to RDS...")
    load_to_rds(cleaned)

    print("\n" + "=" * 50)
    print("PIPELINE COMPLETE — Data is live on AWS RDS!")
    print("=" * 50)