
from dotenv import load_dotenv
import os
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

load_dotenv('.env')
engine = create_engine(
    f"mysql+pymysql://{os.getenv('RDS_USER')}:{quote_plus(os.getenv('RDS_PASSWORD'))}@{os.getenv('RDS_HOST')}/{os.getenv('RDS_DB')}"
)

tables = ['clean_customers','clean_products','clean_sellers',
          'clean_orders','clean_order_items','clean_order_payments','clean_order_reviews']

with engine.connect() as conn:
    for t in tables:
        count = conn.execute(text(f'SELECT COUNT(*) FROM {t}')).fetchone()[0]
        print(f'  {t}: {count:,} rows')