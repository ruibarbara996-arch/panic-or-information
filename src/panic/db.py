import os
import psycopg
from dotenv import load_dotenv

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


if __name__ == "__main__":
    init_db()
    with get_connection() as conn:
        print(conn.execute("SELECT COUNT (*) FROM prices").fetchone())