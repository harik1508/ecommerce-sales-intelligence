import os
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
from dotenv import load_dotenv

script_dir = os.path.dirname(__file__)
dotenv_path = os.path.abspath(os.path.join(script_dir, "..", "..", "config.env"))
load_dotenv(dotenv_path)


def get_env(name):
    value = os.getenv(name)
    if value is None:
        raise RuntimeError(
            f"Missing required environment variable '{name}'. "
            f"Ensure '{dotenv_path}' exists and contains {name}."
        )
    return value


DB_USER = get_env("DB_USER")
DB_PASSWORD = quote_plus(get_env("DB_PASSWORD"))
DB_HOST = get_env("DB_HOST")
DB_NAME = get_env("DB_NAME")

def get_engine():
    return create_engine(
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
    )

def load_all(dataframes):
    """
    Load stage — writes all cleaned dataframes into MySQL.
    """
    engine = get_engine()

    # load order matters for foreign keys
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
            print(f"  [SKIP] {table} not found in dataframes")
            continue

        df = dataframes[table]
        df.to_sql(
            name=f"clean_{table}",   # saves as clean_customers, clean_orders etc.
            con=engine,
            if_exists="replace",
            index=False,
            chunksize=1000
        )
        print(f"  [LOAD] clean_{table}: {len(df):,} rows written to MySQL")

    with engine.connect() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))
        conn.commit()

    print("\nAll tables loaded into MySQL successfully.")


if __name__ == "__main__":
    import sys
    sys.path.append("../..")
    from etl.extract.extract import extract_all
    from etl.transform.transform import transform_all

    print("Running load...\n")
    raw     = extract_all()
    cleaned = transform_all(raw)
    load_all(cleaned)