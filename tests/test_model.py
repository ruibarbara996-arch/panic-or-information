from pytest import approx
from model import posterior

def test_posterior_with_8k():
    assert float(posterior(0.6,0.7,0.1, True)) == approx(420/460)

def test_posterior_without_8k():
    assert float(posterior(0.6, 0.7, 0.1, False)) == approx(180/540)

    