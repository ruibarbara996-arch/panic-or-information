import numpy as np
import pandas as pd
from db import get_connection

BINS = [3,4,5,7, np.inf]

def load_study(share=0.25):
    sql ="""
        SELECT ticker, date, z, abnormal, car_10, max_rev_10, info_8k
        FROM shocks
        WHERE excluded_reason IS NULL AND info_8k IS NOT NULL AND max_rev_10 IS NOT NULL
        ORDER BY date, ticker"""
    
    with get_connection()as conn:
        rows= conn.execute(sql).fetchall()
    df = pd.DataFrame(rows, columns=['ticker', 'date', 'z','abnormal','car_10','max_rev_10','info_8k'])
    df['info_8k']=df['info_8k'].astype(bool)
    df['direction']=np.where(df['z']<0, 'drop','spike')
    df['abs_z']=df['z'].abs()
    df['reverted']=df['max_rev_10']>= share * df['abnormal'].abs()
    df['rev_10']= -np.sign(df['z'])*df['car_10']
    df['size_bucket']= pd.cut(df['abs_z'], bins=BINS, right=False)
    df['bucket'] =df['size_bucket'].cat.codes
    return df

def gap_from_totals(n,k):
    """n, k: arrays of shape (buckets, 2). Column 0 = no 8-k, column 1 = 8-K.
    n = number of shocks, k = number that reverted. Returns the gap in share reverted 
    (no 8-K minus 8-K), averaged over size buckets and weighted by bucket size.
    Buckets where one group is empty are skipped."""
    with np.errstate(divide='ignore', invalid='ignore'):
         share = k/n
    gap=share[:,0]-share[:,1]    
    weights = n.sum(axis=1)
    valid= ~np.isnan(gap)
    return (gap[valid]*weights[valid]).sum()/weights[valid].sum()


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


def plot_by_size(df, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    table= df.groupby(['size_bucket', 'info_8k'], observed=True)['reverted'].agg(['count', 'mean']).unstack('info_8k')
    mean_f, mean_t = table[('mean', False)]*100, table[('mean', True)]*100
    n_f, n_t = table[('count', False)], table[('count', True)]

    labels = ['3 to 4', '4 to 5', '5 to 7', '7 or more']
    x = np.arange(len(labels))
    width = 0.38
    fig, ax = plt.subplots(figsize=(8,5))
    bars_f = ax.bar(x-width/2, mean_f, width, label='non informative 8-K')
    bars_t = ax.bar(x+width/2, mean_t, width, label='informative 8-k')
    for bars, counts in [(bars_f, n_f), (bars_t, n_t)]:
        for bar, n in zip(bars, counts):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height()+1, f'n={n}', ha='center', fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_xlabel('shock size (standard deviation)')
    ax.set_ylabel('% of shocks that reverted (25% recovered within 10 days)')
    ax.set_title('Share of stocks that reverted, by size and 8-K status')
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)

def add_baseline(df, share, up_sorted, down_sorted):
    from baseline import chance_of_reverting
    df = df.copy()
    df['chance']= chance_of_reverting(share*df['abs_z'].to_numpy(), up_sorted, down_sorted)
    df['excess']= df['reverted'].astype(float)-df['chance']
    return df

def bootstrap_excess(df, n_boot=2000, seed=0):
    """Mean excess (actual minus chance) for each griup, resampling whole dates. Column 0 =no 8-K, 1 = 8-K."""
    dates = df['date'].unique()
    position = pd.Series(range(len(dates)), index=dates)
    d = df['date'].map(position).to_numpy()
    g = df['info_8k'].astype(int).to_numpy()
    total = np.zeros((len(dates),2))
    count = np.zeros((len(dates),2))
    np.add.at(total, (d,g), df['excess'].to_numpy())
    np.add.at(count,(d,g),1)
    rng = np.random.default_rng(seed)
    draws = np.empty((n_boot,2)) 
    for i in range(n_boot):
        pick = rng.integers(0, len(dates), len(dates))
        draws[i]= total[pick].sum(axis=0)/ count[pick].sum(axis=0)
    return total.sum(axis=0)/ count.sum(axis=0), draws


if __name__=='__main__':
    from baseline import ordinary_pool

    for share in [0.25, .50, 0.75]:
        df=load_study(share)
        gap, gaps = bootstrap_gap(df)
        low, high = np.percentile(gaps, [2.5, 97.5])
        f = df.loc[~df['info_8k'], 'reverted'].mean()
        t = df.loc[df['info_8k'], 'reverted'].mean()
        print(f'recovery{share:.0%}: no 8-K {f:.1%}, 8-K {t:.1%},'
              f'size-ajusted gap {gap*100:.1f} pts, 95% interval {low*100:.1f} to {high*100:.1f}')


    import os
    os.makedirs('results', exist_ok=True)
    plot_by_size(load_study(), 'results/reverted_by_size.png')
    print('chart saved')

    pools = {
        'ordinary days (|z| < 2)': ordinary_pool(),
        'near-shock days (2 <= |z| < 3)': ordinary_pool(z_min=2.0, z_max=3.0),
    }
    for pool_name, (up_sorted, down_sorted) in pools.items():
            print(pool_name, '- days in the pool:', len(up_sorted))
    for share in [0.25, 0.50, 0.75]:
            df = add_baseline(load_study(share), share, up_sorted, down_sorted)
            point, draws = bootstrap_excess(df)
            low, high = np.percentile(draws, [2.5, 97.5], axis=0)
            for i, name in enumerate(['no 8-K', '8-K']):
                group = df[df['info_8k'] == bool(i)]
                print(f'  recovery {share:.0%}, {name}: actual {group["reverted"].mean():.1%}, '
                      f'chance {group["chance"].mean():.1%}, excess {point[i] * 100:.1f} pts '
                      f'(95% interval {low[i] * 100:.1f} to {high[i] * 100:.1f})')