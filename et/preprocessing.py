"""Align daily weather records with the MODIS composite calendar."""

import numpy as np
import pandas as pd

from .paths import RAW


def prepare():
    raw = pd.read_csv(RAW / "modis.csv", parse_dates=["Date"])
    et = raw.query("Dataset == 'ET_500m'").set_index("Date").sort_index()
    w = pd.read_csv(RAW / "weather.csv").replace(-999, np.nan)
    w.index = pd.to_datetime(
        w.YEAR.astype(str) + w.DOY.astype(str).str.zfill(3), format="%Y%j"
    )
    assert et.index.is_unique and w.index.is_unique and et.aid.nunique() == 1
    assert et.Mean.between(et.Minimum, et.Maximum).all()
    days = np.minimum(8, 366 + et.index.is_leap_year.astype(int) - et.index.dayofyear)
    assert (et.index[:-1] + pd.to_timedelta(days[:-1], unit="D") == et.index[1:]).all()
    weather = w.drop(columns=["YEAR", "DOY"]).loc[et.index.min() :]
    weather.columns = ["Temperature", "Humidity", "Wind", "Sunlight"]
    groups = weather.groupby(
        et.index[et.index.get_indexer(weather.index, method="ffill")]
    )
    assert (groups.count().values == np.array(days)[:, None]).all()
    d = groups.mean()
    d["Days"] = days
    d["ET"] = et.Mean / days
    d["PET"] = raw.query("Dataset=='PET_500m'").set_index("Date").Mean / days
    d.index.name = "Date"
    assert d.notna().all().all()
    return d
