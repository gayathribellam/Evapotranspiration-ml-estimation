"""Use only weather and the start date, never satellite measurements."""

import numpy as np


def features(d):
    x = d[["Temperature", "Humidity", "Wind", "Sunlight"]].copy()
    for k in (1, 2, 3):
        angle = 2 * np.pi * k * (d.index.dayofyear - 1) / 365.25
        x[f"sin{k}"] = np.sin(angle)
        x[f"cos{k}"] = np.cos(angle)
    return x
