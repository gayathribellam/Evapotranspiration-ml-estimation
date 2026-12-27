"""Rebuild all derived data, the fitted model and the public site."""

import joblib

from .fetch_data import fetch
from .paths import MODEL, PERIODS, REPORTS
from .preprocessing import prepare
from .report import render
from .training import train_models


def run():
    fetch()
    d = prepare()
    best, model, predictions, scores = train_models(d)
    if best != "Ridge":
        raise ValueError(
            "The dashboard exporter supports Ridge only. Check validation results before publishing."
        )
    d.to_csv(PERIODS)
    scores.to_csv(REPORTS / "scores.csv", index=False)
    predictions.to_csv(REPORTS / "predictions.csv")
    joblib.dump(model, MODEL)
    render(d, predictions, scores, best)
    print(scores.round(4).to_string(index=False))


if __name__ == "__main__":
    run()
