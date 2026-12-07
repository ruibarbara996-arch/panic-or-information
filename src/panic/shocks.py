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