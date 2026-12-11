from datetime import date

import pandas as pd
from pytest import approx
from priors import ordinary_8k_rate, prior_from_past

DAYS = [date(2018, 7, 30), date(2018, 7, 31), date(2018, 8, 1), date(2018, 8, 2)]


def test_ordinary_8k_rate():
    filings = pd.DataFrame({
        'ticker': ['A', 'B'],
        'accepted_at': pd.to_datetime(['2018-07-31 14:00:00', '2018-08-01 14:00:00'], utc=True),
        'items': ['2.02', '9.01'],
    })
    rate = ordinary_8k_rate(filings, DAYS)
    assert pd.isna(rate[DAYS[0]])
    assert pd.isna(rate[DAYS[1]])
    assert rate[DAYS[2]] == approx(1.0)
    assert rate[DAYS[3]] == approx(1 / 3)


def test_prior_from_past():
    assert prior_from_past(0.46, 0.10) == approx(0.60)
    assert prior_from_past(0.05, 0.10) == approx(0.05)
    assert prior_from_past(0.90, 0.10) == approx(0.95)