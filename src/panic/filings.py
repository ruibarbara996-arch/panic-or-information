import requests
import time
from db import get_connection
import pandas as pd
import logging

log=logging.getLogger(__name__)

HEADERS={'User-Agent': 'Rui Barbara rui.barbara996@gmail.com'}


def save_filings(rows):
    sql="""INSERT INTO filings 
    (ticker, accession_number, filing_date, accepted_at, items)
    VALUES (%s,%s,%s,%s,%s)
    ON CONFLICT (ticker, accession_number) DO NOTHING"""
    with get_connection() as conn:
        conn.cursor().executemany(sql,rows)


def load_all_filings(path, min_date='2016-01-01'):
    cik_map = get_cik_map()
    tickers = pd.read_csv(path)['ticker'].tolist()
    failed=[]
    for ticker in tickers:
        try:
            cik = cik_map.get(ticker)
            if cik is None:
                log.warning('no CIK for %s, skipped', ticker)
                continue
            n=load_filings_for_ticker(ticker, cik, min_date)
            log.info('loaded %s: %d filings', ticker, n)
        except Exception as e:
            log.error('failed %s: %s', ticker, e)
            failed.append(ticker)
    log.info('done, %d failed: %s', len(failed), failed)


def get_cik_map():
    url='https://www.sec.gov/files/company_tickers.json'
    data=requests.get(url, headers=HEADERS, timeout=30).json()
    return {entry['ticker']: entry['cik_str'] for entry in data.values()}


def parse_filings(block, ticker, min_date):
    rows=[]
    for form, accession, date, accepted, items in zip(
        block['form'], block['accessionNumber'], block['filingDate'],
        block['acceptanceDateTime'], block['items']
    ):
        if form == '8-K' and date>= min_date:
            rows.append((ticker, accession, date, accepted, items))
    return rows


def fetch_json(url):
    response=requests.get(url, headers=HEADERS, timeout=30)
    response.raise_for_status()
    time.sleep(0.2)
    return response.json()

def load_filings_for_ticker(ticker, cik, min_date='2016-01-01'):
    padded = str(cik).zfill(10)
    data = fetch_json(f'https://data.sec.gov/submissions/CIK{padded}.json')
    recent = data['filings']['recent']
    rows= parse_filings(recent, ticker, min_date)

    if recent['filingDate'] and recent['filingDate'][-1]> min_date:
        for f in data['filings']['files']:
            if f['filingTo']>= min_date:
                older = fetch_json(f'https://data.sec.gov/submissions/{f["name"]}')
                rows += parse_filings(older,ticker, min_date)

    save_filings(rows)
    return len(rows)

if __name__=='__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    load_all_filings('tickers.csv')




























#if __name__=='__main__':
 #   fake= {
  #      'form': ['8-K', '10-Q', '8-K'],
   #     'accessionNumber': ['a1','a2','a3'],
    #    'filingDate': ['2020-05-01', '2020-05-02','2015-01-01'],
     #   'acceptanceDateTime': [
      #      '2020-05-01T21:00:00.000Z',
       #     '2020-05-02T21:00:00.000Z',
        #    '2025-01-01T21:00:00.000Z',
        #],
        #'items': ['2.02', '','5.02'],
    #}
    #print(parse_filings(fake,'TEST', '2016-01-01'))