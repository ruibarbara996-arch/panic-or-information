import numpy as np
import pandas as pd
from db import get_connection
from shocks import abnormal_returns, market_wide, excursions

def load_all_returns():
    sql="SELECT ticker, date, log_return FROM returns WHERE log_return IS NOT NULL ORDER BY ticker, date"
    with get_connection()as conn:
        rows=conn.execute(sql).fetchall()
    df = pd.DataFrame(rows, columns=['ticker', 'date', 'r'])
    df['r'] = df ['r'].astype(float)
    return df

def ordinary_pool(tickers_path='tickers.csv', z_min=0.0, z_max=2.0):
    """Biggest 10-day rise and fall (in units of that day's sigma) after every ordinary day."""
    returns = load_all_returns()
    spy = returns[returns['ticker'] == 'SPY'] [['date','r']].rename(columns={'r':'m'})
    universe = [t for t in pd.read_csv(tickers_path)['ticker'] if t not in ('SPY','GOOGL')]
    ups, downs = [], []
    for ticker in universe:
        own=returns[returns['ticker'] == ticker][['date','r']]
        df = own.merge(spy, on='date').sort_values('date').reset_index(drop=True)
        out = abnormal_returns(df)
        out['market_wide']= market_wide(out['m'])
        ex = excursions(out['abnormal'])
        ok = (out['z'].abs() >= z_min) & (out['z'].abs() < z_max) & ~out['market_wide'] & ex['up'].notna() & out['sigma'].notna()
        ups.append((ex.loc[ok,'up']/ out.loc[ok, 'sigma']).to_numpy())
        downs.append((ex.loc[ok,'down']/out.loc[ok,'sigma']).to_numpy())
    return np.sort(np.concatenate(ups)), np.sort(np.concatenate(downs))

def chance_of_reverting(bars, up_sorted, down_sorted):
    """For each bar (in sigma units): the share of ordinary 10-day paths that reach it,
    avereged over the directions (a drop reverses by rising, a spike by falling)."""
    share_up = 1 -np.searchsorted(up_sorted, bars, side='left')/len(up_sorted)
    share_down = 1-np.searchsorted(down_sorted, bars, side='left')/len(down_sorted)
    return (share_up+share_down)/2