import numpy as np
import pandas as pd
from analysis import BINS, load_study
from db import get_connection
from events import load_filings, load_trading_days
from labels import event_day, is_informative


def load_prices():
    with get_connection() as conn:
        rows = conn.execute("select ticker, date, close, volume from prices order by ticker, date").fetchall()
    df = pd.DataFrame(rows, columns=['ticker', 'date', 'close', 'volume'])
    df['close'] = df['close'].astype(float)
    df['volume'] = df['volume'].astype(float)
    return df


def volume_features(prices):
    """rel_volume = today's volume / mean volume of the previous 20 trading days."""
    prices = prices.sort_values(['ticker', 'date']).copy()
    past = prices.groupby('ticker')['volume'].transform(lambda s: s.rolling(20).mean().shift(1))
    prices['rel_volume'] = prices['volume'] / past
    return prices[['ticker', 'date', 'rel_volume']]


def spy_returns(prices):
    spy = prices[prices['ticker'] == 'SPY'].sort_values('date')
    return pd.DataFrame({'date': spy['date'].to_numpy(),
                         'spy_ret': np.log(spy['close']).diff().to_numpy()})


def item_types(filings, trading_days):
    """One row per (ticker, event day) with an informative 8-K; earnings=True if item 2.02 is in it."""
    informative = filings[filings['items'].apply(is_informative)].copy()
    informative['date'] = [event_day(x, trading_days) for x in informative['accepted_at']]
    informative = informative[informative['date'].notna()]
    informative['earnings'] = informative['items'].fillna('').apply(
        lambda s: '2.02' in [part.strip() for part in s.split(',')])
    return informative.groupby(['ticker', 'date'])['earnings'].any().reset_index()


def add_features(df):
    """Add the model's inputs to any table of shocks (needs ticker, date, abnormal, z, info_8k)."""
    prices = load_prices()
    df = df.merge(volume_features(prices), on=['ticker', 'date'], how='left')
    df = df.merge(spy_returns(prices), on='date', how='left')
    df = df.merge(item_types(load_filings(), load_trading_days()), on=['ticker', 'date'], how='left')
    has_8k = df['info_8k'].astype(bool)
    df['item_type'] = np.where(has_8k, np.where(df['earnings'] == True, 'earnings', 'other'), 'none')
    df['abs_z'] = df['z'].abs()
    df['sigma'] = (df['abnormal'] / df['z']).abs()
    df['is_drop'] = df['abnormal'] < 0
    return df


def build_features(share=0.25):
    return add_features(load_study(share))


def size_adjusted_gap(df, flag, n_boot=2000, seed=0):
    """Share reverted when flag is False minus when flag is True, averaged over size buckets
    (weights = shocks per bucket, only buckets with both groups). Interval: resample whole dates.
    Returns gap, low, high, n_false, n_true."""
    group = np.asarray(flag, dtype=bool).astype(int)
    date_idx, dates = pd.factorize(df['date'])
    bucket = pd.cut(df['abs_z'], BINS, right=False).cat.codes.to_numpy()
    k = len(BINS) - 1
    n = np.zeros((len(dates), k, 2))
    hit = np.zeros_like(n)
    np.add.at(n, (date_idx, bucket, group), 1.0)
    np.add.at(hit, (date_idx, bucket, group), df['reverted'].astype(float).to_numpy())

    def gap_of(rows):
        counts = n[rows].sum(axis=0)
        hits = hit[rows].sum(axis=0)
        ok = (counts[:, 0] > 0) & (counts[:, 1] > 0)
        if not ok.any():
            return np.nan
        share = hits / np.maximum(counts, 1)
        weight = counts.sum(axis=1) * ok
        return float(((share[:, 0] - share[:, 1]) * weight).sum() / weight.sum())

    rng = np.random.default_rng(seed)
    boot = [gap_of(rng.integers(0, len(dates), len(dates))) for _ in range(n_boot)]
    low, high = np.nanpercentile(boot, [2.5, 97.5])
    return gap_of(np.arange(len(dates))), low, high, int(n[:, :, 0].sum()), int(n[:, :, 1].sum())


def report(name, df, flag):
    gap, low, high, n_false, n_true = size_adjusted_gap(df, flag)
    if min(n_false, n_true) < 100:
        verdict = 'INCONCLUSIVE (fewer than 100 in a group)'
    elif low > 0:
        verdict = 'SUPPORTED (interval above zero)'
    else:
        verdict = 'NOT SUPPORTED (interval includes zero or is negative)'
    print(f"{name}: gap {gap * 100:.1f} pts (95% {low * 100:.1f} to {high * 100:.1f}), "
          f"n={n_false} vs {n_true} -> {verdict}")


if __name__ == '__main__':
    df = build_features()
    print('shocks:', len(df), '| missing rel_volume:', int(df['rel_volume'].isna().sum()),
          '| missing spy_ret:', int(df['spy_ret'].isna().sum()))
    print(df['item_type'].value_counts())
    print(df[['rel_volume', 'spy_ret', 'sigma', 'abs_z']].describe().round(3))

    no_8k = df[(df['item_type'] == 'none') & df['rel_volume'].notna()]
    report('P1 no-8-K: ordinary volume minus high volume (>1.5x)', no_8k, no_8k['rel_volume'] > 1.5)
    with_8k = df[df['item_type'] != 'none']
    report('P2 8-K: other items minus earnings (2.02)', with_8k, with_8k['item_type'] == 'earnings')