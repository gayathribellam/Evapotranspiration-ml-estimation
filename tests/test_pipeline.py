"""Regression checks using the committed, reproducible artifacts."""

import json
import unittest

import joblib
import numpy as np
import pandas as pd

from et.evaluation import evaluate
from et.features import features
from et.paths import MODEL, PERIODS, REPORTS, SITE


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = pd.read_csv(PERIODS, index_col="Date", parse_dates=True)
        cls.out = pd.read_csv(
            REPORTS / "predictions.csv", index_col="Date", parse_dates=True
        )

    def test_period_coverage(self):
        d = self.data
        self.assertTrue(d.index.is_unique)
        self.assertEqual(len(d), 691)
        np.testing.assert_array_equal(
            d.index[:-1] + pd.to_timedelta(d.Days.iloc[:-1], unit="D"), d.index[1:]
        )
        self.assertEqual(set(d.Days), {5, 6, 8})

    def test_no_satellite_inputs(self):
        x = features(self.data)
        pd.testing.assert_frame_equal(
            x, features(self.data.drop(columns=["ET", "PET", "Days"]))
        )
        self.assertEqual(x.shape[1], 10)

    def test_holdout(self):
        pd.testing.assert_index_equal(
            self.out.index, self.data.loc["2017":"2019"].index
        )
        pred = joblib.load(MODEL).predict(features(self.data.loc[self.out.index]))
        np.testing.assert_allclose(pred, self.out.Ridge)
        scores = pd.read_csv(REPORTS / "scores.csv").query("Start == 2017")
        pd.testing.assert_frame_equal(
            evaluate(self.out, 2017), scores.reset_index(drop=True), atol=1e-10
        )

    def test_dashboard_parameters(self):
        html = SITE.read_text(encoding="utf8")
        params = json.loads(html.split("const model=")[1].split(";")[0])
        x = features(self.data)
        normalized = (x.to_numpy() - params["mean"]) / params["scale"]
        browser = normalized @ params["coef"] + params["intercept"]
        np.testing.assert_allclose(browser, joblib.load(MODEL).predict(x))
        self.assertEqual(html.count('class="plotly-graph-div"'), 17)
        self.assertEqual(html.count('role="tabpanel"'), 5)
        for key in ("eda", "features", "training", "evaluation", "prediction"):
            self.assertIn(f'aria-controls="panel-{key}"', html)
            self.assertIn(f'id="panel-{key}"', html)
