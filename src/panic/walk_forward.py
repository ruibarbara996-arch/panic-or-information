from datetime import date, timedelta

import numpy as np
import pandas as pd
from events import load_filings, load_trading_days
from features import build_features
from priors import add_posterior, ordinary_8k_rate
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FULL = ['log_abs_z', 'is_drop', 'log_rel_volume', 'spy_ret', 'log_sigma', 'is_earnings', 'is_other_8k']
SIZE_ONLY = ['log_abs_z']
EMBARGO_DAYS = 14

def add_model_columns(df):
    """Turn features into the numeric columns the models use."""
    df = df.copy()
    df['log_abs_z'] = np.log(df['abs_z'])
    df['log_rel_volume'] = np.log(df['rel_volume'])
    df['log_sigma'] = np.log(df['sigma'])
    df['is_drop'] = df['is_drop'].astype(float)
    df['is_earnings'] = (df['item_type'] == 'earnings').astype(float)
    df['is_other_8k'] = (df['item_type'] == 'other').astype(float)
    return df


def prepare(share=0.25):
    """Shocks with the posterior and numeric model inputs. Target y = reverted."""
    df = build_features(share)
    rate = ordinary_8k_rate(load_filings(), load_trading_days())
    df = add_posterior(df, rate)
    df = add_model_columns(df)
    df['y'] = df['reverted'].astype(int)
    df['year'] = df['date'].map(lambda d: d.year)
    return df.reset_index(drop=True)


def walk_forward(df, first_test_year=2018):
    """For each test year: train on shocks dated before the year minus a 14-day gap, predict that year."""
    parts = []
    for year in sorted(df['year'].unique()):
        if year < first_test_year:
            continue
        cutoff = date(year, 1, 1) - timedelta(days=EMBARGO_DAYS)
        train = df[df['date'] < cutoff]
        test = df[df['year'] == year]
        if len(test) == 0 or train['y'].nunique() < 2:
            continue
        out = test[['date', 'year', 'y']].copy()
        out['post'] = 1 - test['posterior'].to_numpy()
        for name, cols in [('lr', FULL), ('size', SIZE_ONLY)]:
            model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
            model.fit(train[cols], train['y'])
            out[name] = model.predict_proba(test[cols])[:, 1]
        parts.append(out)
    return pd.concat(parts).reset_index(drop=True)


def pooled_auc(res, n_boot=1000, seed=0):
    """AUC of each scorer on all test shocks, with date-resampled intervals for the AUCs and gaps."""
    names = ['post', 'size', 'lr']
    y = res['y'].to_numpy()
    scores = {k: res[k].to_numpy() for k in names}
    groups = list(res.groupby('date').indices.values())
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(groups), len(groups))
        rows = np.concatenate([groups[i] for i in pick])
        boots.append([roc_auc_score(y[rows], scores[k][rows]) for k in names])
    boots = np.array(boots)
    point = {k: roc_auc_score(y, scores[k]) for k in names}
    return names, point, boots


def show_interval(label, point_value, draws):
    low, high = np.percentile(draws, [2.5, 97.5])
    print(f"{label}: {point_value:.3f} (95% {low:.3f} to {high:.3f})")


if __name__ == '__main__':
    df = prepare()
    res = walk_forward(df)
    print('test shocks:', len(res), '| share reverted:', round(res['y'].mean(), 3),
          '| always-guess-reverted: AUC 0.500')

    by_year = res.groupby('year').apply(lambda g: pd.Series({
        'n': len(g),
        'posterior': roc_auc_score(g['y'], g['post']),
        'size_only': roc_auc_score(g['y'], g['size']),
        'full_lr': roc_auc_score(g['y'], g['lr']),
    }))
    print(by_year.round(3).to_string())

    names, point, boots = pooled_auc(res)
    print('--- pooled over all test years ---')
    for i, name in enumerate(names):
        show_interval(f'AUC {name}', point[name], boots[:, i])
    show_interval('full_lr minus posterior', point['lr'] - point['post'], boots[:, 2] - boots[:, 0])
    show_interval('full_lr minus size_only', point['lr'] - point['size'], boots[:, 2] - boots[:, 1])
    show_interval('posterior minus size_only', point['post'] - point['size'], boots[:, 0] - boots[:, 1])