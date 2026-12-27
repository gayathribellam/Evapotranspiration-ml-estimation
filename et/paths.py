"""Locations shared by the CLI, notebook and dashboard builder."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
PERIODS = ROOT / "data/processed/periods.csv"
MODEL = ROOT / "models/model.joblib"
REPORTS = ROOT / "reports"
TEMPLATE = ROOT / "dashboard/prediction.html"
SITE = ROOT / "docs/index.html"
