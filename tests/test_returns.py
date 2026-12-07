from pytest import approx
from returns import daily_returns

def test_daily_returns_know_values():
    closes = [100,110,99]
    assert daily_returns(closes)== approx([0.1,-0.1])