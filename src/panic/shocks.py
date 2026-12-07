import pandas as pd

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