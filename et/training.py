"""Train on earlier years and select by validation RMSE."""

import pandas as pd
from sklearn.ensemble import (
    ExtraTreesRegressor,
    GradientBoostingRegressor,
    RandomForestRegressor,
)
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

from .evaluation import evaluate, seasonal_mean
from .features import features


def candidates():
    return {
        "XGBoost": XGBRegressor(
            n_estimators=150, max_depth=2, learning_rate=0.04, n_jobs=2, random_state=42
        ),
        "Ridge": make_pipeline(StandardScaler(), Ridge(alpha=3)),
        "Random forest": RandomForestRegressor(
            n_estimators=300, min_samples_leaf=3, random_state=42
        ),
        "Extra trees": ExtraTreesRegressor(
            n_estimators=300, min_samples_leaf=3, random_state=42
        ),
        "Gradient boosting": GradientBoostingRegressor(
            max_depth=2, n_estimators=120, learning_rate=0.04, random_state=42
        ),
    }


def fit_window(d, start):
    x = features(d)
    train = d.index.year < start
    test = (d.index.year >= start) & (d.index.year < start + 3)
    y = d.ET[train]
    out = d.loc[test, ["ET"]].copy()
    out["Seasonal mean"] = seasonal_mean(y, out.index)
    models = candidates()
    for name, model in models.items():
        model.fit(x[train], y)
        out[name] = model.predict(x[test])
    return models, out, evaluate(out, start)


def train_models(d):
    _, _, validation = fit_window(d, 2014)
    candidates_only = validation[validation.Model != "Seasonal mean"]
    best = candidates_only.loc[candidates_only.RMSE.idxmin(), "Model"]
    models, out, test = fit_window(d, 2017)
    return best, models[best], out, pd.concat([validation, test], ignore_index=True)
