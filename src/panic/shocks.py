import pandas as pd
import numpy as np

def abnormal_returns(df, window=60):
    """df has columns r (stock log return and m (SPY log return), sorted by date)"""
    df = df.copy()
    cov = df['r'].rolling(window).cov(df['m'])
    var = df['m'].rolling(window).var()
    df['beta'] = (cov/var).shift(1)
    df['abnormal'] = df['r'] -df['beta']*df['m']
    df['sigma'] = df['abnormal'].rolling(window).std().shift(1)
    df['z'] = df ['abnormal']/df['sigma']
    return df



def market_wide(m , window=60, k=2):
    mean = m.rolling(window).mean().shift(1)
    sigma = m.rolling(window).std().shift(1)
    return ((m-mean)/sigma).abs()>=k

def flag_exclusions(cands, n_tickers, max_share=0.10):
    cands = cands.copy()
    per_date = cands.groupby('date')['ticker'].transform('count')
    too_many = per_date / n_tickers > max_share
    cands['excluded_reason'] = None
    cands.loc[too_many, 'excluded_reason'] = 'market_share'
    cands.loc[cands['market_wide'], 'excluded_reason'] = 'spy_move'
    return cands

#cumulative abnormal return (CAR)

def forward_car(abnormal, horizons =(1,5,10,20)):
    """car_N at day t= su of abnormal returns on days t+1 ...t+N."""
    out = pd.DataFrame(index=abnormal.index)
    for n in horizons:
        out[f'car_{n}']= abnormal.rolling(n).sum().shift(-n)
    return out


def max_reversal(abnormal, window=10):
    """Best reversal reached within 'window' days after each day.
    NaN if full window isn't available."""
    paths = pd.concat([abnormal.rolling(h).sum().shift(-h) for h in range(1, window+1)], axis=1)
    signed = paths.mul(-np.sign(abnormal), axis=0)
    return signed.max(axis=1, skipna=False)

def excursions(abnormal, window=10):
    """largest rise ('up') and largest fall ('down', as a positive number) of the cumulative
    abnormal return within 'window' days after each day. NaN if the full window isn't available."""
    paths = pd.concat([abnormal.rolling(h).sum().shift(-h) for h in range(1, window+1)], axis=1)
    return pd.DataFrame({'up': paths.max(axis=1, skipna=False),
                         'down': (-paths).max(axis=1, skipna=False)})
