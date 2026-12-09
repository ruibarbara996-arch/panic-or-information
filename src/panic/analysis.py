import numpy as np
import pandas as pd
from db import get_connection

BINS = [3,4,5,7, np.inf]

def load_study():
    sql ="""
        SELECT ticker, date, z, abnormal, car_10, max_rev_10, info_8k
        FROM shocks
        WHERE excluded_reason IS NULL AND info_8k IS NOT NULL AND max_rev_10 IS NOT NULL
        ORDER BY date, ticker
"""
    with get_connection()as conn:
        rows= conn.execute(sql).fetchall()
    df = pd.DataFrame(rows, columns=['ticker', 'date', 'z','abnormal','car_10','max_rev_10','info_8k'])
    df['info_8k']=df['info_8k'].astype(bool)
    df['direction']=np.where(df['z']<0, 'drop','spike')
    df['abs_z']=df['z'].abs()
    df['reverted']=df['max_rev_10']>= 0.25 * df['abnormal'].abs()
    df['rev_10']= -np.sign(df['z'])*df['car_10']
    df['size_bucket']= pd.cut(df['abs_z'], bins=BINS, right=False)
    df['bucket'] =df['size_bucket'].cat.codes
    return df

def gap_from_totals(n,k):
    """n, k: arrays of shape (buckets, 2). Column 0 = no 8-k, column 1 = 8-K.
    n = number of shocks, k = number that reverted. Returns the gap in share reverted 
    (no 8-K minus 8-K), averaged over size buckets and weighted by bucket size."""
    share =k/n
    gap = share[:,0] - share[:,1]
    weights =n.sum(axis=1)
    return (gap*weights).sum()/weights.sum()

def bootstrap_gap(df, n_boot=2000, seed=0):
    dates= df['date'].unique()
    position = pd.Series(range(len(dates)), index=dates)
    d = df['date'].map(position).to_numpy()
    b = df['bucket'].to_numpy()
    g =df['info_8k'].astype(int).to_numpy()
    n = np.zeros((len(dates), len(BINS)-1,2))
    k = np.zeros((len(dates), len(BINS)-1,2))
    np.add.at(n, (d,b,g),1)
    np.add.at(k, (d,b,g),df['reverted'].to_numpy().astype(float))
    rng = np.random.default_rng(seed)
    gaps = np.empty(n_boot)
    for i in range(n_boot):
        pick = rng.integers(0, len(dates), len(dates))
        gaps[i] = gap_from_totals(n[pick].sum(axis=0), k[pick].sum(axis=0))
    return gap_from_totals(n.sum(axis=0), k.sum(axis=0)), gaps


if __name__=='__main__':
    df=load_study()
    print('shocks:', len(df), ' distinct dates:', df['date'].nunique())

    by_size =df.groupby(['size_bucket', 'info_8k'], observed=True)['reverted'].agg(['count','mean'])
    print(by_size.round(3).unstack('info_8k'))

    gap, gaps = bootstrap_gap(df)
    low, high = np.percentile(gaps,[2.5, 97.5])
    print('size-adjusted gap(no 8-K minus 8-k), points:', round(gap*100,1))
    print('95% interval, resampling dates:', round(low*100,1), 'to', round(high*100,1))
    print('share of resamples with gap <= 0', round((gaps<=0).mean(),4))