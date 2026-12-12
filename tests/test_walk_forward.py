from datetime import date

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from walk_forward import FULL, walk_forward


def make_fake(years):
    rng = np.random.default_rng(1)
    rows = []
    for year in years:
        for _ in range(100):
            row = {c: rng.normal() for c in FULL}
            row.update(date=date(year, 6, 15), year=year, posterior=rng.uniform(), y=int(row['log_abs_z'] > 0))
            rows.append(row)
    return pd.DataFrame(rows)


def test_walk_forward_tests_only_later_years_and_learns():
    res = walk_forward(make_fake([2016, 2017, 2018, 2019]), first_test_year=2018)
    assert sorted(res['year'].unique()) == [2018, 2019]
    assert roc_auc_score(res['y'], res['lr']) > 0.95
    assert roc_auc_score(res['y'], res['size']) > 0.95