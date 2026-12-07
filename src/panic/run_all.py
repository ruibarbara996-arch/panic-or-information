import logging
from datetime import datetime, timedelta, timezone

from db import init_db
from load_all import load_universe
from news import load_all_news
from filings import load_all_filings

TICKERS = 'tickers.csv'
PRICE_START = datetime (2016,1,1)
NEWS_START= datetime(2026, 4, 29, tzinfo=timezone.utc)

def main():
    logging.basicConfig(
        level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s'
    )
    log= logging.getLogger('run_all')

    log.info('1/4 creating tables')
    init_db()

    log.info('2/4 loading prices')
    load_universe(TICKERS, PRICE_START, datetime.now() -timedelta(days=1))

    log.info('3/4 loading news')
    load_all_news(TICKERS, NEWS_START, datetime.now(timezone.utc))

    log.info('4/4 loading filings')
    load_all_filings(TICKERS)

    log.info('all done')

if __name__=='__main__':
    main()