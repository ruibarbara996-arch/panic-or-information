import numpy as np
from pytest import approx
from baseline import chance_of_reverting

def test_chance_of_reverting():
    up=np.array([1.0, 2.0, 3.0, 4.0])
    down=np.array([0.0,0.0,0.0,0.0])
    result= chance_of_reverting(np.array([2.5,0.0]),up, down)
    assert result[0] == approx(0.25)
    assert result[1] == approx(1.0)

    