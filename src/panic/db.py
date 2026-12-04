import os
import psycopg
from dotenv import load_dotenv
from datetime import datetime
from data import get_bars


load_dotenv()

def get_connection():
    return psycopg.connect(
        host="127.0.0.1",
        port="5432",
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )

def init_db():
    with open("sql/schema.sql") as f:
        schema = f.read()
    with get_connection() as conn:
        conn.execute(schema)


def load_ticker(ticker, start, end):
    df = get_bars(ticker, start, end)   
    df['date']=df['timestamp'].dt.date
    rows = [
        (r.symbol, r.date, r.open, r.high ,r.low, r.close, int(r.volume))
        for r in df.itertuples()
    ]    
    sql = """INSERT INTO prices (ticker, date, open, high, low, close, volume)
            VALUES (%s,%s,%s,%s,%s,%s,%s) 
            ON CONFLICT (ticker, date) DO NOTHING"""

    with get_connection() as conn:
        conn.cursor().executemany(sql,rows)


if __name__ == "__main__":
    init_db()
    load_ticker('AAPL', datetime(2016,1,1), datetime(2026,12,2))
    with get_connection() as conn:
        print(conn.execute("SELECT COUNT (*) FROM prices").fetchone())