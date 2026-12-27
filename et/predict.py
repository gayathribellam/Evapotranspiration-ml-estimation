import argparse

import joblib
import pandas as pd

from .features import features
from .paths import MODEL

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Estimate period-average ET from matching period-average weather"
    )
    parser.add_argument("csv", help="CSV with Date,Temperature,Humidity,Wind,Sunlight")
    args = parser.parse_args()
    x = features(pd.read_csv(args.csv, index_col="Date", parse_dates=["Date"]))
    if (
        x.isna().any().any()
        or not x.Humidity.between(0, 100).all()
        or (x[["Wind", "Sunlight"]] < 0).any().any()
    ):
        parser.error("Check missing values, humidity, wind and radiation")
    print(
        pd.Series(
            joblib.load(MODEL).predict(x), index=x.index, name="ET_mm_day"
        ).to_csv(),
        end="",
    )
