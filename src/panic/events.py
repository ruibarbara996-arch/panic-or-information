import pandas as pd
from shocks import abnormal_returns, market_wide
from db import get_connection

def load_returns(ticker):
    with get_connection() as conn:
        rows = conn.execute(
            'SELECT date, log_return FROM returns '
            'WHERE ticker = %s AND log_return IS NOT NULL ORDER BY date',
        (ticker,),
        ).fetchall()
    df = pd.DataFrame(rows, columns=['date', 'r'])
    df['r']= df['r'].astype(float)
    return df

def find_shocks(ticker, spy, threshold=3):
    df = load_returns(ticker).merge(spy, on='date')
    out = abnormal_returns(df)
    out['market_wide'] = market_wide(out['m'])
    out['ticker'] = ticker
    return out[(out['z'].abs() >= threshold) & (~out['market_wide'])]

if __name__=='__main__':
    spy=load_returns('SPY').rename(columns={'r':'m'})
    tickers = pd.read_csv('tickers.csv')['ticker'].tolist()
    tickers = [t for t in tickers if t not in ('SPY', 'GOOGL')]
    all_shocks = pd.concat([find_shocks(t, spy) for t in tickers])
    print('total shocks:', len(all_shocks))
    print('drops:', (all_shocks['z']<0).sum(), 'spikes:', (all_shocks['z']>0).sum())
    print(all_shocks.groupby('ticker').size().describe())

counts =all_shocks.groupby('ticker').size().sort_values()
print(counts.head(5))
print(counts.tail(5))