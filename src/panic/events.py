import pandas as pd
from shocks import abnormal_returns, market_wide, flag_exclusions
from db import get_connection


def load_returns(ticker):
    with get_connection() as conn:
        rows = conn.execute(
            'SELECT date, log_return FROM returns '
            'WHERE ticker = %s AND log_return IS NOT NULL ORDER BY date',
            (ticker,),
        ).fetchall()
    df = pd.DataFrame(rows, columns=['date', 'r'])
    df['r'] = df['r'].astype(float)
    return df


def find_candidates(ticker, spy, threshold=3):
    df = load_returns(ticker).merge(spy, on='date')
    out = abnormal_returns(df)
    out['market_wide'] = market_wide(out['m'])
    out['ticker'] = ticker
    return out[out['z'].abs() >= threshold]

def save_shocks(df):
    cols = ['ticker', 'date','r', 'beta', 'abnormal', 'z', 'excluded_reason']
    rows = [tuple(x) for x in df[cols].itertuples(index=False, name=None)]
    sql = """ INSERT INTO shocks
    (ticker, date, r, beta, abnormal, z, excluded_reason)
    VALUES (%s,%s,%s,%s,%s,%s,%s)"""
    with get_connection() as conn:
        conn.execute('TRUNCATE shocks')
        conn.cursor().executemany(sql, rows)
    return len(rows)


if __name__ == '__main__':
    spy = load_returns('SPY').rename(columns={'r': 'm'})
    tickers = pd.read_csv('tickers.csv')['ticker'].tolist()
    tickers = [t for t in tickers if t not in ('SPY', 'GOOGL')]
    cands = pd.concat([find_candidates(t, spy) for t in tickers])
    flagged = flag_exclusions(cands, n_tickers=len(tickers))
    print('candidates:', len(flagged))
    print(flagged['excluded_reason'].fillna('kept').value_counts())
    print('saved:', save_shocks(flagged))