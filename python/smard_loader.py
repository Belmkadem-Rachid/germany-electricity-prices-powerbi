"""
smard_loader.py - download German electricity data from SMARD.de and load it into MySQL.

What it does
1. Downloads hourly day-ahead prices (DE/LU) and hourly solar + wind generation (DE)
   from the public SMARD chart-data API (Bundesnetzagentur).
2. Converts the timestamps from UTC to German local time (Europe/Berlin).
3. Saves one CSV file: smard_prices_generation.csv (price + solar + wind per hour)
4. Optional (--update-csv): adds the new hours to the two CSV files Power BI reads
   (sql/prices_clean_2024_2026.csv and sql/generation_clean_2024_2026.csv), so
   "run the script -> Refresh in Power BI" brings the dashboard up to date.
5. Optional (--mysql): inserts the same new hours into the MySQL tables prices_clean and generation.
Both steps only add hours after the last hour already stored, and fill in solar/wind values
that SMARD publishes later, so the script can run every day.

Usage
    pip install requests pandas mysql-connector-python
    python smard_loader.py --start 2024-01-01                # only download to smard_prices_generation.csv
    python smard_loader.py --update-csv                      # update the Power BI CSV files (starts 3 days before their last day)
    python smard_loader.py --update-csv --mysql              # update the CSV files and MySQL
    (MySQL login is read from the environment: MYSQL_USER, MYSQL_PASSWORD, MYSQL_HOST)

Note: since 1 Oct 2025 the day-ahead market trades 15-minute products; SMARD's
"hour" resolution gives the hourly value, which this project uses.
"""
import argparse
import os

import pandas as pd
import requests

BASE = "https://www.smard.de/app/chart_data"
PRICE = (4169, "DE-LU")                      # day-ahead price, EUR/MWh
GENERATION = {                               # generation, MWh per hour
    "solar_mwh": (4068, "DE"),
    "wind_onshore_mwh": (4067, "DE"),
    "wind_offshore_mwh": (1225, "DE"),
}
WEEK_MS = 7 * 24 * 3600 * 1000


def fetch_series(filter_id, region, start_ms, end_ms):
    """Return a pandas Series (index = UTC time) for one SMARD filter."""
    idx = requests.get(f"{BASE}/{filter_id}/{region}/index_hour.json", timeout=30).json()
    values = {}
    for ts in idx["timestamps"]:
        if ts < start_ms - WEEK_MS or ts > end_ms:
            continue
        url = f"{BASE}/{filter_id}/{region}/{filter_id}_{region}_hour_{ts}.json"
        for t, v in requests.get(url, timeout=30).json()["series"]:
            if start_ms <= t <= end_ms and v is not None:
                values[t] = v
    s = pd.Series(values, dtype="float64").sort_index()
    s.index = pd.to_datetime(s.index, unit="ms", utc=True)
    return s


def to_local(df):
    """UTC index -> German local time columns, same layout as prices_clean."""
    local = df.index.tz_convert("Europe/Berlin")
    df = df.copy()
    df.insert(0, "start_time", local.strftime("%Y-%m-%d %H:%M:%S"))
    df["day"] = local.strftime("%Y-%m-%d")
    df["yr"] = local.year
    df["month_no"] = local.month
    df["hour_of_day"] = local.hour
    df["weekday"] = local.day_name()
    df["is_weekend"] = (local.dayofweek >= 5).astype(int)
    return df.reset_index(drop=True)


PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRICES_CSV = os.path.join(PROJECT_DIR, "sql", "prices_clean_2024_2026.csv")
GENERATION_CSV = os.path.join(PROJECT_DIR, "sql", "generation_clean_2024_2026.csv")


def fmt(x):
    return "" if pd.isna(x) else f"{float(x):.2f}"


def update_csv(data):
    """Append new hours to the Power BI CSV files and fill in late solar/wind values."""
    prices = pd.read_csv(PRICES_CSV, dtype=str, keep_default_na=False)
    gen = pd.read_csv(GENERATION_CSV, dtype=str, keep_default_na=False)
    last_time = prices["start_time"].max()                    # ISO text, so text order = time order
    last_id = prices["id"].astype(int).max()

    new = data.dropna(subset=["price_de"])
    new = new[new["start_time"] > last_time].reset_index(drop=True)
    ids = [str(last_id + 1 + i) for i in range(len(new))]
    new_prices = pd.DataFrame({
        "id": ids, "start_time": new["start_time"], "price_de": new["price_de"].map(fmt),
        "price_neighbours": "", "day": new["day"], "yr": new["yr"].astype(str),
        "month_no": new["month_no"].astype(str), "hour_of_day": new["hour_of_day"].astype(str),
        "weekday": new["weekday"], "is_weekend": new["is_weekend"].astype(str),
    })
    new_gen = pd.DataFrame({
        "id": ids, "start_time": new["start_time"], "solar_mwh": new["solar_mwh"].map(fmt),
        "wind_onshore_mwh": new["wind_onshore_mwh"].map(fmt),
        "wind_offshore_mwh": new["wind_offshore_mwh"].map(fmt),
    })

    # fill in hours that were saved before SMARD published their solar/wind values
    late = data.dropna(subset=["solar_mwh"]).drop_duplicates("start_time").set_index("start_time")
    gap = (gen["solar_mwh"] == "") & gen["start_time"].isin(late.index)
    for col in ["solar_mwh", "wind_onshore_mwh", "wind_offshore_mwh"]:
        gen.loc[gap, col] = gen.loc[gap, "start_time"].map(late[col]).map(fmt)

    pd.concat([prices, new_prices]).to_csv(PRICES_CSV, index=False, lineterminator="\n")
    pd.concat([gen, new_gen]).to_csv(GENERATION_CSV, index=False, lineterminator="\n")
    print(f"Power BI CSV files: added {len(new_prices)} new hours, filled in solar/wind for {int(gap.sum())} hours")


def csv_last_day():
    return pd.read_csv(PRICES_CSV, usecols=["day"])["day"].max()


def load_mysql(data):
    """Insert hours that are newer than the last hour in prices_clean (prices + generation share one id)."""
    import mysql.connector

    con = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database="energy_project",
    )
    cur = con.cursor()
    cur.execute("SELECT MAX(start_time), COALESCE(MAX(id), 0) FROM prices_clean")
    last_time, last_id = cur.fetchone()
    new = data.dropna(subset=["price_de"])
    if last_time is not None:
        new = new[pd.to_datetime(new["start_time"]) > pd.Timestamp(last_time)]
    new = new.reset_index(drop=True)
    new["id"] = range(last_id + 1, last_id + 1 + len(new))

    def val(x):
        return None if pd.isna(x) else float(x)

    cur.executemany(
        "INSERT INTO prices_clean (id, start_time, price_de, price_neighbours, day, yr, "
        "month_no, hour_of_day, weekday, is_weekend) VALUES (%s,%s,%s,NULL,%s,%s,%s,%s,%s,%s)",
        [(int(r.id), r.start_time, round(float(r.price_de), 2), r.day, int(r.yr), int(r.month_no),
          int(r.hour_of_day), r.weekday, int(r.is_weekend)) for r in new.itertuples()],
    )
    cur.executemany(
        "INSERT INTO generation (id, start_time, solar_mwh, wind_onshore_mwh, wind_offshore_mwh) "
        "VALUES (%s,%s,%s,%s,%s)",
        [(int(r.id), r.start_time, val(r.solar_mwh), val(r.wind_onshore_mwh), val(r.wind_offshore_mwh))
         for r in new.itertuples()],
    )
    # Generation is published later than prices: fill in hours that were saved with NULL before
    late = data.dropna(subset=["solar_mwh"])
    cur.executemany(
        "UPDATE generation SET solar_mwh = %s, wind_onshore_mwh = %s, wind_offshore_mwh = %s "
        "WHERE start_time = %s AND solar_mwh IS NULL",
        [(val(r.solar_mwh), val(r.wind_onshore_mwh), val(r.wind_offshore_mwh), r.start_time)
         for r in late.itertuples()],
    )
    con.commit()
    print(f"MySQL: added {len(new)} new hours to prices_clean and generation, "
          f"filled in missing solar/wind values where SMARD has published them")
    con.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default=None,
                    help="first day (local), e.g. 2024-01-01; default = 3 days before the last day in the CSV files")
    ap.add_argument("--end", default=None, help="last day (local), default = tomorrow (day-ahead prices are published around 13:00)")
    ap.add_argument("--mysql", action="store_true", help="also insert new rows into MySQL")
    ap.add_argument("--update-csv", action="store_true", help="also update the CSV files Power BI reads")
    a = ap.parse_args()

    first_day = a.start or (pd.Timestamp(csv_last_day()) - pd.Timedelta(days=3)).strftime("%Y-%m-%d")
    start = pd.Timestamp(first_day, tz="Europe/Berlin")
    end = pd.Timestamp(a.end, tz="Europe/Berlin") if a.end else (pd.Timestamp.now(tz="Europe/Berlin").normalize() + pd.Timedelta(days=1))
    end = end + pd.Timedelta(hours=23)
    s_ms, e_ms = int(start.tz_convert("UTC").timestamp() * 1000), int(end.tz_convert("UTC").timestamp() * 1000)

    series = {"price_de": fetch_series(*PRICE, s_ms, e_ms)}
    series.update({k: fetch_series(f, r, s_ms, e_ms) for k, (f, r) in GENERATION.items()})
    data = to_local(pd.concat(series, axis=1).sort_index())   # joined on UTC time, so DST hours stay correct

    data.to_csv("smard_prices_generation.csv", index=False)
    print(f"Saved {data['price_de'].notna().sum()} price hours and {data['solar_mwh'].notna().sum()} "
          f"generation hours ({data['start_time'].min()} to {data['start_time'].max()})")

    if a.update_csv:
        update_csv(data)
    if a.mysql:
        load_mysql(data)


if __name__ == "__main__":
    main()
