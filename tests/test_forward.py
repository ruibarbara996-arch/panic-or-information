import numpy as np
from forward import clean


def test_clean_turns_numpy_and_nan_into_database_values():
    assert clean(np.float64(1.5)) == 1.5
    assert clean(np.bool_(True)) is True
    assert clean(float('nan')) is None
    assert clean('earnings') == 'earnings'