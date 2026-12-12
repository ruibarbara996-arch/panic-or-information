import numpy as np
import pandas as pd
from pytest import approx
from features import size_adjusted_gap, volume_features


def test_rel_volume_excludes_today():
    volume = [100.0] * 21 + [200.0]
    prices = pd.DataFrame({'ticker': 'A', 'date': list(range(22)), 'volume': volume})
    out = volume_features(prices).set_index('date')['rel_volume']
    assert np.isnan(out[19])
    assert out[20] == approx(1.0)
    assert out[21] == approx(2.0)


def test_size_adjusted_gap_hand_checked():
    df = pd.DataFrame({'date': [1, 2, 3, 4], 'abs_z': [3.5] * 4,
                       'reverted': [True, False, False, False]})
    flag = [False, False, True, True]
    gap, low, high, n_false, n_true = size_adjusted_gap(df, flag, n_boot=50)
    assert gap == approx(0.5)
    assert (n_false, n_true) == (2, 2)