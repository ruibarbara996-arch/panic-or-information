import os
import pandas as pd
from dotenv import load_dotenv
from alpaca.data.historical.news import NewsClient
from alpaca.data.requests import NewsRequest
from db import get_connection, init_db
import logging
import time
from datetime import datetime, timezone

load_dotenv()
log=logging.getLogger(__name__)
client= NewsClient(os.getenv('ALPACA_KEY'), os.getenv('ALPACA_SECRET'))


def load_news_for_ticker(ticker, start, end):
    request= NewsRequest(symbols=ticker, start=start, end=end)
    articles= client.get_news(request).data['news']
    rows=[
        ('alpaca', str(a.id), ticker, a.created_at, 'second', a.headline, a.url, a.source)
        for a in articles
    ]

    sql= """INSERT INTO news
    (source, source_id, ticker, published_at, time_precision, headline, url, publisher)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    ON CONFLICT (source, source_id, ticker) DO NOTHING"""

    with get_connection() as conn:
        conn.cursor().executemany(sql,rows)
    return len(rows)

def load_all_news(path, start, end):
    tickers=pd.read_csv(path)['ticker'].tolist()
    failed=[]
    for ticker in tickers:
        try:
            n=load_news_for_ticker(ticker, start, end)
            log.info('loaded %s: %d articles', ticker, n)
        except Exception as e:
            log.error('failed %s: %s', ticker, e)
            failed.append(ticker)
        time.sleep(0.3)
    log.info('done, %d failed: %s', len(failed), failed)

if __name__=='__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    init_db()
    load_all_news(
        "tickers.csv",
        datetime(2026, 4, 29, tzinfo=timezone.utc),
        datetime(2026, 12, 4, tzinfo=timezone.utc),
)  