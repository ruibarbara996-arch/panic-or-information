from pathlib import Path

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from walk_forward import FULL, SIZE_ONLY, prepare

FULL_PATH = Path('models/model_v1.joblib')
SIZE_PATH = Path('models/model_v1_size.joblib')


def train(df, features=FULL, version='v1', share=0.25):
    """Fit a logistic regression on every shock in df and bundle it with what is needed to reuse it."""
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(df[features], df['y'])
    return {'version': version, 'features': list(features), 'share': share,
            'trained_through': str(df['date'].max()), 'n_train': int(len(df)), 'model': model}


def save(bundle, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, path)


def load(path=FULL_PATH):
    return joblib.load(path)


def score(bundle, df):
    """Probability that each shock reverts, using only the frozen model's own inputs."""
    return bundle['model'].predict_proba(df[bundle['features']])[:, 1]


if __name__ == '__main__':
    df = prepare()
    full = train(df, FULL)
    size = train(df, SIZE_ONLY)
    save(full, FULL_PATH)
    save(size, SIZE_PATH)
    print('frozen v1 | shocks:', full['n_train'], '| trained through:', full['trained_through'])
    for name, weight in zip(FULL, full['model'][-1].coef_[0]):
        print(f'  {name:16s} {weight:+.3f}')