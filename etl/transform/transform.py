import pandas as pd

def transform_all(dataframes):
    """
    Transform stage — cleans, enriches and prepares all dataframes.
    Returns cleaned dictionary of dataframes.
    """

    # ── ORDERS ──────────────────────────────────────────────────
    orders = dataframes["orders"].copy()

    # parse datetime columns
    dt_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]
    for col in dt_cols:
        orders[col] = pd.to_datetime(orders[col], errors="coerce")

    # engineer new columns
    orders["purchase_year"]  = orders["order_purchase_timestamp"].dt.year
    orders["purchase_month"] = orders["order_purchase_timestamp"].dt.month
    orders["purchase_day"]   = orders["order_purchase_timestamp"].dt.day_name()

    orders["delivery_days"] = (
        orders["order_delivered_customer_date"] -
        orders["order_purchase_timestamp"]
    ).dt.days

    orders["is_late"] = (
        orders["order_delivered_customer_date"] >
        orders["order_estimated_delivery_date"]
    ).astype(int)

    # drop rows with no purchase timestamp
    orders.dropna(subset=["order_purchase_timestamp"], inplace=True)

    print(f"  [TRANSFORM] orders: {len(orders):,} rows — added delivery_days, is_late, purchase_year/month/day")
    dataframes["orders"] = orders

    # ── CUSTOMERS ───────────────────────────────────────────────
    customers = dataframes["customers"].copy()
    customers["customer_city"]  = customers["customer_city"].str.title().str.strip()
    customers["customer_state"] = customers["customer_state"].str.upper().str.strip()
    customers.drop_duplicates(subset=["customer_id"], inplace=True)
    print(f"  [TRANSFORM] customers: {len(customers):,} rows — cleaned city/state formatting")
    dataframes["customers"] = customers

    # ── PRODUCTS ────────────────────────────────────────────────
    products = dataframes["products"].copy()
    products.dropna(subset=["product_category_name"], inplace=True)
    products["product_category_name"] = products["product_category_name"].str.strip()
    print(f"  [TRANSFORM] products: {len(products):,} rows — dropped null categories")
    dataframes["products"] = products

    # ── ORDER ITEMS ─────────────────────────────────────────────
    order_items = dataframes["order_items"].copy()
    order_items["shipping_limit_date"] = pd.to_datetime(
        order_items["shipping_limit_date"], errors="coerce"
    )
    order_items["total_item_value"] = order_items["price"] + order_items["freight_value"]
    order_items.dropna(subset=["price"], inplace=True)
    print(f"  [TRANSFORM] order_items: {len(order_items):,} rows — added total_item_value")
    dataframes["order_items"] = order_items

    # ── ORDER PAYMENTS ───────────────────────────────────────────
    order_payments = dataframes["order_payments"].copy()
    order_payments.dropna(subset=["payment_value"], inplace=True)
    order_payments = order_payments[order_payments["payment_value"] > 0]
    print(f"  [TRANSFORM] order_payments: {len(order_payments):,} rows — removed zero/null payments")
    dataframes["order_payments"] = order_payments

    # ── ORDER REVIEWS ────────────────────────────────────────────
    order_reviews = dataframes["order_reviews"].copy()
    for col in ["review_creation_date", "review_answer_timestamp"]:
        order_reviews[col] = pd.to_datetime(order_reviews[col], errors="coerce")
    order_reviews["review_comment_message"].fillna("No comment", inplace=True)
    order_reviews["review_comment_title"].fillna("No title", inplace=True)
    print(f"  [TRANSFORM] order_reviews: {len(order_reviews):,} rows — filled null comments")
    dataframes["order_reviews"] = order_reviews

    # ── SELLERS ──────────────────────────────────────────────────
    sellers = dataframes["sellers"].copy()
    sellers["seller_city"]  = sellers["seller_city"].str.title().str.strip()
    sellers["seller_state"] = sellers["seller_state"].str.upper().str.strip()
    print(f"  [TRANSFORM] sellers: {len(sellers):,} rows — cleaned city/state formatting")
    dataframes["sellers"] = sellers

    print("\nAll transformations complete.")
    return dataframes


if __name__ == "__main__":
    import sys
    sys.path.append("../..")
    from etl.extract.extract import extract_all

    print("Running transform...\n")
    raw = extract_all()
    cleaned = transform_all(raw)