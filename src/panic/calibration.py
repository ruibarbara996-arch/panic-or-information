import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from analysis import load_study
from baseline import chance_of_reverting, ordinary_pool
from events import load_filings, load_trading_days
from priors import add_posterior, ordinary_8k_rate

EDGES = [0, 0.30, 0.40, 0.60, 1.01]
LABELS = ['<0.30', '0.30-0.40', '0.40-0.60', '>=0.60']


def build(share=0.25):
    """Shocks with posterior, bucket, and the chance of reverting on an ordinary day."""
    df = load_study(share)
    rate = ordinary_8k_rate(load_filings(), load_trading_days())
    df = add_posterior(df, rate)
    up_sorted, down_sorted = ordinary_pool()
    df['chance'] = chance_of_reverting(share * df['abs_z'].to_numpy(), up_sorted, down_sorted)
    df['post_bucket'] = pd.cut(df['posterior'], EDGES, labels=LABELS, right=False)
    return df


def by_bucket(df, n_boot=2000, seed=0):
    """Per bucket: n, share reverted, chance, excess, and a 95% interval from resampling dates."""
    k = len(LABELS)
    date_idx, dates = pd.factorize(df['date'])
    bucket_idx = df['post_bucket'].cat.codes.to_numpy()

    n = np.zeros((len(dates), k))
    hit = np.zeros((len(dates), k))
    chance = np.zeros((len(dates), k))
    np.add.at(n, (date_idx, bucket_idx), 1.0)
    np.add.at(hit, (date_idx, bucket_idx), df['reverted'].astype(float).to_numpy())
    np.add.at(chance, (date_idx, bucket_idx), df['chance'].to_numpy())

    def excess_of(rows):
        total_n = n[rows].sum(axis=0)
        with np.errstate(invalid='ignore', divide='ignore'):
            return (hit[rows].sum(axis=0) - chance[rows].sum(axis=0)) / total_n

    everything = np.arange(len(dates))
    rng = np.random.default_rng(seed)
    boot = np.array([excess_of(rng.integers(0, len(dates), len(dates))) for _ in range(n_boot)])

    total_n = n.sum(axis=0)
    out = pd.DataFrame({
        'bucket': LABELS,
        'n': total_n.astype(int),
        'share_reverted': hit.sum(axis=0) / total_n,
        'chance': chance.sum(axis=0) / total_n,
        'excess': excess_of(everything),
        'low': np.nanpercentile(boot, 2.5, axis=0),
        'high': np.nanpercentile(boot, 97.5, axis=0),
    })
    return out


def plot(table, path='results/excess_by_posterior.png'):
    fig, ax = plt.subplots(figsize=(7, 4))
    x = np.arange(len(table))
    ax.bar(x, table['excess'] * 100, color='#4c78a8')
    ax.errorbar(x, table['excess'] * 100,
                yerr=[(table['excess'] - table['low']) * 100, (table['high'] - table['excess']) * 100],
                fmt='none', ecolor='black', capsize=4)
    ax.axhline(0, color='black', linewidth=1)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{b}\n(n={n})" for b, n in zip(table['bucket'], table['n'])])
    ax.set_xlabel('Posterior probability that the shock is informed')
    ax.set_ylabel('Share reverted minus chance (pts)')
    ax.set_title('Does a lower posterior mean more reversal than chance?')
    fig.tight_layout()
    fig.savefig(path, dpi=150)


if __name__ == '__main__':
    table = by_bucket(build())
    pd.options.display.float_format = '{:.3f}'.format
    print(table.to_string(index=False))
    plot(table)
    print('saved results/excess_by_posterior.png')