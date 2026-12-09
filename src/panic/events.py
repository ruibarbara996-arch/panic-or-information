import pandas as pd
from shocks import abnormal_returns, market_wide, flag_exclusions
from db import get_connection
from labels import label_8k
from shocks import abnormal_returns, market_wide, flag_exclusions, forward_car, max_reversal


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
    out = out.join(forward_car(out['abnormal']))
    out['market_wide'] = market_wide(out['m'])
    out['ticker'] = ticker
    out['max_rev_10'] = max_reversal(out['abnormal'])
    return out[out['z'].abs() >= threshold]

def save_shocks(df):
    cols = ['ticker', 'date', 'r', 'beta', 'abnormal', 'z', 'excluded_reason',
            'info_8k', 'car_1', 'car_5', 'car_10', 'car_20', 'max_rev_10']
    rows = []
    for row in df[cols].itertuples(index=False, name=None):
        rows.append(tuple(None if pd.isna(v) else v for v in row))
    placeholders = ', '.join(['%s'] * len(cols))
    sql = f"INSERT INTO shocks ({', '.join(cols)}) VALUES ({placeholders})"
    with get_connection() as conn:
        conn.execute('TRUNCATE shocks')
        conn.cursor().executemany(sql, rows)
    return len(rows)

def load_filings():
    with get_connection() as conn:
        rows = conn.execute('SELECT ticker, accepted_at, items FROM filings').fetchall()
        df = pd.DataFrame(rows, columns=['ticker', 'accepted_at','items'])
        df['accepted_at'] = pd.to_datetime(df['accepted_at'], utc=True)
        return df

def load_trading_days():
    with get_connection() as conn:
        rows = conn.execute("SELECT date FROM prices WHERE ticker = 'SPY' ORDER BY date").fetchall()
    return [r[0] for r in rows]



if __name__ == '__main__':
    spy = load_returns('SPY').rename(columns={'r': 'm'})
    tickers = pd.read_csv('tickers.csv')['ticker'].tolist()
    tickers = [t for t in tickers if t not in ('SPY', 'GOOGL')]
    cands = pd.concat([find_candidates(t, spy) for t in tickers])
    flagged = flag_exclusions(cands, n_tickers=len(tickers))
    labelled = label_8k(flagged, load_filings(), load_trading_days())
    print('candidates:', len(flagged))
    print(flagged['excluded_reason'].fillna('kept').value_counts())
    print('saved:', save_shocks(labelled))