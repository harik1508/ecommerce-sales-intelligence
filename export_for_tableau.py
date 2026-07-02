import os
import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv(".env")

engine = create_engine(
    f"mysql+pymysql://{os.getenv('RDS_USER')}:{quote_plus(os.getenv('RDS_PASSWORD'))}@{os.getenv('RDS_HOST')}/{os.getenv('RDS_DB')}"
)

# create tableau folder
os.makedirs("C:/ecommerce_project/tableau", exist_ok=True)

print("Exporting tables from RDS to CSV for Tableau...\n")

# export main analysis table — one joined flat table
# Tableau works best with a single wide table
query = """
SELECT 
    o.order_id,
    o.order_status,
    o.order_purchase_timestamp,
    o.purchase_year,
    o.purchase_month,
    o.delivery_days,
    o.is_late,
    c.customer_city,
    c.customer_state,
    oi.product_id,
    oi.seller_id,
    oi.price,
    oi.freight_value,
    oi.total_item_value,
    op.payment_type,
    op.payment_value,
    op.payment_installments,
    r.review_score,
    p.product_category_name,
    ct.product_category_name_english
FROM clean_orders o
LEFT JOIN clean_customers c ON o.customer_id = c.customer_id
LEFT JOIN clean_order_items oi ON o.order_id = oi.order_id
LEFT JOIN clean_order_payments op ON o.order_id = op.order_id
LEFT JOIN clean_order_reviews r ON o.order_id = r.order_id
LEFT JOIN clean_products p ON oi.product_id = p.product_id
LEFT JOIN clean_category_translation ct ON p.product_category_name = ct.product_category_name
WHERE o.order_status = 'delivered'
"""

print("Building main analysis table (joining all tables)...")
df = pd.read_sql(query, engine)
df.to_csv("C:/ecommerce_project/tableau/ecommerce_main.csv", index=False)
print(f"  ✓ ecommerce_main.csv: {len(df):,} rows exported\n")

print("Export complete! File saved to C:/ecommerce_project/tableau/")