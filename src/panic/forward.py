from datetime import date

import numpy as np
import pandas as pd
from analysis import load_study
from db import get_connection
from events import load_filings, load_trading_days
from features import add_features
from freeze import FULL_PATH, SIZE_PATH, load, score
from priors import add_posterior, ordinary_8k_rate
from walk_forward import FULL, add_model_columns

# First trading day after the model was frozen (tag model-v1, Sat 2026-12-12).
FORWARD_START = date(2026, 12, 14)
SHARE = 0.25
VERSION = 'v1'
COLS = ['ticker', 'date', 'abnormal', 'z', 'info_8k', 'item_type', 'rel_volume',
        'prior', 'posterior', 'score_full', 'score_size']


def clean(value):
    """Python-native value for the database; NaN becomes None."""
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and np.isnan(value):
        return None
    return value


def find_new_shocks(version=VERSION):
    """Kept, labelled shocks from FORWARD_START on whose next-day return is not known yet
    and that are not in the log already."""
    sql = """
        SELECT s.ticker, s.date, s.abnormal, s.z, s.info_8k
        FROM shocks s
        WHERE s.excluded_reason IS NULL
          AND s.info_8k IS NOT NULL
          AND s.car_1 IS NULL
          AND s.date >= %s
          AND NOT EXISTS (SELECT 1 FROM forward_log f
                          WHERE f.ticker = s.ticker AND f.date = s.date AND f.model_version = %s)
        ORDER BY s.date, s.ticker
    """
    with get_connection() as conn:
        rows = conn.execute(sql, (FORWARD_START, version)).fetchall()
    df = pd.DataFrame(rows, columns=['ticker', 'date', 'abnormal', 'z', 'info_8k'])
    df['info_8k'] = df['info_8k'].astype(bool)
    return df


def score_new(new, full, size):
    """Features, posterior and the two frozen scores for new shocks. Shocks missing an input are dropped."""
    df = add_features(new)
    study = load_study(SHARE)
    rate = ordinary_8k_rate(load_filings(), load_trading_days())
    both = pd.concat([study[['ticker', 'date', 'info_8k']].astype({'info_8k': bool}),
                      new[['ticker', 'date', 'info_8k']]], ignore_index=True)
    post = add_posterior(both, rate)[['ticker', 'date', 'prior', 'posterior']]
    df = df.merge(post, on=['ticker', 'date'], how='left')
    df = add_model_columns(df)
    df = df.dropna(subset=FULL)
    df['score_full'] = score(full, df)
    df['score_size'] = score(size, df)
    return df


def save_log(df, version=VERSION):
    sql = """
        INSERT INTO forward_log (model_version, ticker, date, abnormal, z, info_8k, item_type,
                                 rel_volume, prior, posterior, score_full, score_size)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT DO NOTHING
    """
    rows = [(version,) + tuple(clean(v) for v in rec) for rec in df[COLS].itertuples(index=False)]
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.executemany(sql, rows)
    return len(rows)


def fill_outcomes(share=SHARE):
    """Copy the 10-day outcome from shocks into the log once the window is complete."""
    sql = """
        UPDATE forward_log f
        SET max_rev_10 = s.max_rev_10,
            reverted = s.max_rev_10 >= %s * ABS(s.abnormal),
            outcome_filled_at = now()
        FROM shocks s
        WHERE f.ticker = s.ticker AND f.date = s.date
          AND f.max_rev_10 IS NULL AND s.max_rev_10 IS NOT NULL
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (share,))
            return cur.rowcount


if __name__ == '__main__':
    full, size = load(FULL_PATH), load(SIZE_PATH)
    assert full['version'] == VERSION and size['version'] == VERSION, 'wrong model version'

    new = find_new_shocks()
    print('new shocks to score:', len(new))
    if len(new):
        scored = score_new(new, full, size)
        print('scored:', len(scored), '| dropped for missing inputs:', len(new) - len(scored))
        print('saved:', save_log(scored))
    print('outcomes filled:', fill_outcomes())

    with get_connection() as conn:
        total, done = conn.execute(
            "SELECT count(*), count(reverted) FROM forward_log WHERE model_version = %s", (VERSION,)).fetchone()
    print(f'forward log {VERSION}: {total} shocks logged, {done} with a finished outcome')