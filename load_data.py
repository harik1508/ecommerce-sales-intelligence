import pandas as pd
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

MYSQL_USER     = "root"
MYSQL_PASSWORD = quote_plus("Harish@15082002")
DATA_FOLDER    = "C:/ecommerce_project/data"

engine = create_engine(
    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@127.0.0.1/ecommerce_db"
)

tables = [
    ("customers",            "olist_customers_dataset.csv"),
    ("products",             "olist_products_dataset.csv"),
    ("sellers",              "olist_sellers_dataset.csv"),
    ("category_translation", "product_category_name_translation.csv"),
    ("orders",               "olist_orders_dataset.csv"),
    ("order_items",          "olist_order_items_dataset.csv"),
    ("order_payments",       "olist_order_payments_dataset.csv"),
    ("order_reviews",        "olist_order_reviews_dataset.csv"),
]

datetime_columns = {
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ],
    "order_reviews": [
        "review_creation_date",
        "review_answer_timestamp"
    ],
    "order_items": [
        "shipping_limit_date"
    ]
}

# disable foreign keys and drop all tables cleanly first
with engine.connect() as conn:
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
    for table_name, _ in reversed(tables):
        conn.execute(text(f"DROP TABLE IF EXISTS {table_name}"))
        print(f"Dropped table: {table_name}")
    conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
    conn.commit()
    print("\nAll old tables cleared. Starting fresh import...\n")

# now load each CSV fresh
for table_name, csv_file in tables:
    csv_path = f"{DATA_FOLDER}/{csv_file}"
    print(f"Loading {table_name} ...")

    df = pd.read_csv(csv_path)

    # parse datetime columns
    if table_name in datetime_columns:
        for col in datetime_columns[table_name]:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")

    df.to_sql(
        name=table_name,
        con=engine,
        if_exists="replace",
        index=False,
        chunksize=1000
    )

    print(f"  ✓ {len(df):,} rows loaded into '{table_name}'\n")

print("=" * 40)
print("All 8 tables loaded successfully!")
print("=" * 40)