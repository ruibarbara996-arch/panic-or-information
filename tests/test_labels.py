from datetime import date, datetime, timezone
from labels import event_day, is_informative, label_8k
import pandas as pd



DAYS=[date(2018, 7, 30), date(2018, 7, 31), date(2018, 8, 1), date(2018, 8, 2), date(2018, 8, 6)]

def test_after_the_close_goes_to_next_trading_day():
    accepted = datetime(2018, 7,31 ,20, 30, tzinfo=timezone.utc)
    assert event_day(accepted, DAYS) == date(2018,8,1)

def test_before_the_close_stays_on_the_same_day():
    accepted= datetime(2018, 7, 31, 13, 0, tzinfo=timezone.utc)
    assert event_day(accepted, DAYS) == date(2018,7,31)

def test_weekend_goes_to_next_trading_day():
    accepted= datetime(2018, 8, 4, 15, 9, tzinfo=timezone.utc)
    assert event_day(accepted, DAYS) == date(2018,8,6)

def test_sunday_goes_to_next_trading_day():
    accepted = datetime(2018,8,5,15,0, tzinfo=timezone.utc)
    assert event_day(accepted, DAYS) == date(2018,8,6)

def test_is_informative():
    assert is_informative('2.02,9.01') is True
    assert is_informative('9.01') is False
    assert is_informative('5.07,9.01') is False
    assert is_informative('5.02') is True
    assert is_informative('') is False
    assert is_informative(None) is False

def test_label_8k():
    filings = pd.DataFrame({
        'ticker': ['A','B'],
        'accepted_at': pd.to_datetime(['2018-07-31 20:30', '2018-08-02 15:00']).tz_localize('UTC'),
        'items': ['2.02,9.01','9.01']
    })
    shocks=pd.DataFrame({
        'ticker': ['A', 'A', 'B', 'B'],
        'date': [date(2018, 8, 1), date(2018, 8, 2), date(2018, 8, 1), date(2018, 8, 2)],
    })

    out = label_8k(shocks,filings, DAYS)
    assert list(out['info_8k']) == [True, False, None, False]