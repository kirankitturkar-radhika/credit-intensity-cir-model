"""Download the FRED series used by the notebook into data/fred_raw.csv.

Series: BAA10Y, AAA10Y (Moody's spreads over the 10-year Treasury), DGS5 (5-year Treasury yield),
and the ICE BofA option-adjusted spread indices by rating (used only for the 2023-2026 rating cross-section).
The data are not redistributed in this repository; this script fetches them from FRED.
"""
import io
import urllib.request
from pathlib import Path

import pandas as pd

SERIES = ["BAA10Y", "AAA10Y", "DGS5", "BAMLC0A1CAAA", "BAMLC0A2CAA", "BAMLC0A3CA",
          "BAMLC0A4CBBB", "BAMLH0A1HYBB", "BAMLH0A2HYB", "BAMLH0A3HYC"]
URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}"

frames = []
for sid in SERIES:
    with urllib.request.urlopen(URL.format(sid), timeout=60) as r:
        df = pd.read_csv(io.BytesIO(r.read()))
    df.columns = ["date", sid]
    df[sid] = pd.to_numeric(df[sid], errors="coerce")
    frames.append(df.set_index("date"))

out = pd.concat(frames, axis=1).sort_index()
# The report uses data retrieved in November 2026. Trim to that date so results reproduce exactly.
# Remove this line to extend the test window to the latest available data.
out = out.loc[:"2026-11-09"]
Path("data").mkdir(exist_ok=True)
out.to_csv("data/fred_raw.csv")
print(f"Wrote data/fred_raw.csv with {len(out)} rows, {out.index.min()} to {out.index.max()}")
