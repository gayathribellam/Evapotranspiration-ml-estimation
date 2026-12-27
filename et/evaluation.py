"""Regression metrics and a historical seasonal benchmark."""

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def seasonal_mean(history, dates):
    return history.groupby(history.index.dayofyear).mean().loc[dates.dayofyear].values


def evaluate(out, start):
    rows = []
    for name in out.columns.drop("ET"):
        p = out[name]
        rows.append(
            [
                start,
                name,
                r2_score(out.ET, p),
                mean_absolute_error(out.ET, p),
                np.sqrt(mean_squared_error(out.ET, p)),
                (p - out.ET).mean(),
            ]
        )
    return pd.DataFrame(rows, columns=["Start", "Model", "R2", "MAE", "RMSE", "Bias"])
