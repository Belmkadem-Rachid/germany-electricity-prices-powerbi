"""
Regression check: how much do solar and wind lower the day-ahead price?

Model (ordinary least squares, hourly data):
    price = a + b1 * solar_GW + b2 * wind_GW + hour + month + year + weekend effects

The hour, month, year and weekend dummies keep time-of-day and season out of
the solar/wind effects. Run from the project folder:
    python python/regression.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
prices = pd.read_csv(PROJECT_DIR / "sql" / "prices_clean_2024_2026.csv")
gen = pd.read_csv(PROJECT_DIR / "sql" / "generation_clean_2024_2026.csv")

d = prices.merge(gen[["id", "solar_mwh", "wind_onshore_mwh", "wind_offshore_mwh"]], on="id")
d = d.dropna(subset=["price_de", "solar_mwh", "wind_onshore_mwh", "wind_offshore_mwh"])
d["solar_gw"] = d["solar_mwh"] / 1000
d["wind_gw"] = (d["wind_onshore_mwh"] + d["wind_offshore_mwh"]) / 1000


def ols(data, controls):
    dummies = pd.get_dummies(data[controls].astype(str), drop_first=True).astype(float)
    X = np.column_stack([np.ones(len(data)), data["solar_gw"], data["wind_gw"], dummies.values])
    y = data["price_de"].values
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    r2 = 1 - resid.var() / y.var()
    return coef[1], coef[2], r2


print(f"Hours used: {len(d):,}\n")
print(f"{'Sample':<10}{'Solar €/MWh per GW':>20}{'Wind €/MWh per GW':>20}{'R²':>8}")
s, w, r2 = ols(d, ["hour_of_day", "month_no", "yr", "is_weekend"])
print(f"{'All':<10}{s:>20.2f}{w:>20.2f}{r2:>8.2f}")
for yr, part in d.groupby("yr"):
    s, w, r2 = ols(part, ["hour_of_day", "month_no", "is_weekend"])
    print(f"{yr:<10}{s:>20.2f}{w:>20.2f}{r2:>8.2f}")
