import numpy as np
import pandas as pd
from freeze import load, save, score, train
from pytest import approx
from walk_forward import FULL


def test_saved_model_gives_same_scores(tmp_path):
    rng = np.random.default_rng(0)
    df = pd.DataFrame(rng.normal(size=(200, len(FULL))), columns=FULL)
    df['y'] = (df['log_abs_z'] > 0).astype(int)
    df['date'] = pd.Timestamp('2026-01-01').date()
    bundle = train(df)
    path = tmp_path / 'm.joblib'
    save(bundle, path)
    again = load(path)
    assert again['trained_through'] == '2026-01-01'
    assert score(again, df) == approx(score(bundle, df))