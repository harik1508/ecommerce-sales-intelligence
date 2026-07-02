import os
from dotenv import load_dotenv
import pymysql
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text

load_dotenv('.env')

host = os.getenv('RDS_HOST')
user = os.getenv('RDS_USER')
pwd = os.getenv('RDS_PASSWORD')
db = os.getenv('RDS_DB')

print('RDS_HOST=', host)
print('RDS_USER=', user)
print('RDS_DB=', db)

with pymysql.connect(host=host, user=user, password=pwd) as conn:
    with conn.cursor() as cur:
        cur.execute('SHOW DATABASES')
        print('databases=', [row[0] for row in cur.fetchall()])
        cur.execute(f'CREATE DATABASE IF NOT EXISTS `{db}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
        print('Ensured database exists:', db)
    conn.commit()

engine = create_engine(f'mysql+pymysql://{user}:{quote_plus(pwd)}@{host}/{db}')
with engine.connect() as conn:
    result = conn.execute(text('SELECT DATABASE()'))
    print('Connected to SQLAlchemy database:', result.scalar())
