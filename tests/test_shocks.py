import numpy as np
import pandas as pd
from pytest import approx
from shocks import abnormal_returns, flag_exclusions, forward_car, max_reversal, excursions


def test_stock_that_doubles_the_market_has_beta_two_and_no_abnormal():
    m = np.random.default_rng(0).normal(0, 0.01, 200)
    df = pd.DataFrame({'r': 2 * m, 'm': m})
    out = abnormal_returns(df)
    assert out['beta'].iloc[-1] == approx(2)
    assert out['abnormal'].iloc[-1] == approx(0, abs=1e-9)


def test_flag_exclusions_marks_both_rules():
    cands = pd.DataFrame({
        'ticker': ['A', 'B', 'C', 'D'],
        'date': ['d1', 'd1', 'd2', 'd3'],
        'market_wide': [False, False, False, True],
    })
    out = flag_exclusions(cands, n_tickers=10)
    assert list(out['excluded_reason']) == ['market_share', 'market_share', None, 'spy_move']

def test_forward_car():
    out = forward_car(pd.Series([0.0,1.0,2.0,3.0,4.0]), horizons=(1,2))
    assert out['car_1'].iloc[0]==1.0
    assert out['car_2'].iloc[1]==5.0
    assert pd.isna(out['car_2'].iloc[3])

def test_max_reversal():
    abnormal = pd.Series([-4.0,1.0,1.0,5.0])
    result = max_reversal(abnormal, window=2)
    assert result[0]==approx(2.0)
    assert result[1]==approx(-1.0)
    assert pd.isna(result[2])
    assert pd.isna(result[3])

def test_excursions():
    abnormal= pd.Series([-4.0,1.0,1.0,5.0])
    result = excursions(abnormal, window=2)
    assert result['up'][0]== approx(2.0)
    assert result['up'][1]== approx(6.0)
    assert result['down'][0]==approx(-1.0)
    assert result['down'][1]==approx(-1.0)
    assert pd.isna(result['up'][2])
    assert pd.isna(result['down'][3])
    