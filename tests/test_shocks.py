import numpy as np
import pandas as pd
from pytest import approx
from shocks import abnormal_returns

def test_stock_that_doubles_the_market_has_beta_two_and_no_abnormal():
    m = np.random.default_rng(0).normal(0, 0.01, 200)
    df = pd.DataFrame({'r': 2 * m, 'm':m})
    out = abnormal_returns(df)
    assert out ['beta'].iloc[-1] == approx(2)
    assert out ['abnormal'].iloc[-1] == approx(0, abs==1e-9)

