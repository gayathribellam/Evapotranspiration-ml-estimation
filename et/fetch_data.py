"""Fetch only the public statistics file and check it against the training input."""

from hashlib import sha256
from urllib.request import urlopen

from .paths import RAW


def fetch():
    target = RAW / "modis.csv"
    url = "https://www.kaggle.com/api/v1/datasets/download/haakakak/evapotranspirationmodisitaly/MOD16A2GF-006-Statistics.csv"
    if target.exists():
        data = target.read_bytes()
    else:
        with urlopen(url, timeout=60) as response:
            data = response.read()
    if (
        sha256(data).hexdigest()
        != "7d56dbef4016f33b90291ec7ec89bc12ba7e346e81afd855cad817faf7a4796f"
    ):
        raise SystemExit(
            "Unexpected file. Check the Kaggle dataset version before training."
        )
    if not target.exists():
        target.write_bytes(data)
    print("Verified modis.csv")


if __name__ == "__main__":
    fetch()
