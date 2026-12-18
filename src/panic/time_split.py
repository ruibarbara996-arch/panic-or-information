import numpy as np
from analysis import load_study, bootstrap_gap


def gap_report(df, label):
    gap, gaps = bootstrap_gap(df)
    low, high = np.percentile(gaps, [2.5, 97.5])
    f = df.loc[~df['info_8k'], 'reverted'].mean()
    t = df.loc[df['info_8k'], 'reverted'].mean()
    print(f'{label}: {len(df)} shocks, {df["date"].min()} to {df["date"].max()}; '
          f'no 8-K {f:.1%}, 8-K {t:.1%}, size-adjusted gap {gap * 100:.1f} pts '
          f'(95% interval {low * 100:.1f} to {high * 100:.1f})')


if __name__ == '__main__':
    df = load_study()
    df['year'] = df['date'].map(lambda d: d.year)
    cut = df['date'].sort_values().iloc[len(df) // 2]
    print('split date (median shock date):', cut)
    gap_report(df[df['date'] < cut], 'first half')
    gap_report(df[df['date'] >= cut], 'second half')
    print()
    for year in sorted(df['year'].unique()):
        gap_report(df[df['year'] == year], str(year))