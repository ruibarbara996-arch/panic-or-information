import logging
import time
from datetime import datetime
import pandas as pd
from db import init_db, load_ticker

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
log = logging.getLogger(__name__)

def load_universe(path,start, end):
    tickers =pd.read_csv(path)['ticker'].tolist()
    failed=[]
    for ticker in tickers:
        try:
            load_ticker(ticker, start, end)
            log.info('loaded %s', ticker)
        except Exception as e:
            log.error('failed %s: %s', ticker, e)
            failed.append(ticker)
        time.sleep(0.3)
    log.info('done, %d failed: %s', len(failed), failed)

if __name__=='__main__':
    init_db()
    load_universe('tickers.csv', datetime(2016,1,1), datetime(2026,12,2))