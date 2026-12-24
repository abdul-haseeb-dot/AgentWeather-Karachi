"""Check that Open-Meteo has usable history for every target at our location.

Run from the repo root:  python check_sources.py
Needs: requests, pandas, pyyaml. No API key.
"""
from datetime import date, timedelta

import pandas as pd
import requests
import yaml

with open("config/config.yaml", encoding="utf-8") as f:
    loc = yaml.safe_load(f)["location"]

end = date.today() - timedelta(days=2)
start = end - timedelta(days=365)

SOURCES = {
    "weather": (
        "https://historical-forecast-api.open-meteo.com/v1/forecast",
        "temperature_2m,relative_humidity_2m,precipitation,"
        "wind_speed_10m,wind_direction_10m,uv_index",
    ),
    "air_quality": (
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        "us_aqi,pm2_5,pm10,uv_index",
    ),
}

for name, (url, variables) in SOURCES.items():
    params = {
        "latitude": loc["latitude"],
        "longitude": loc["longitude"],
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "hourly": variables,
        "timezone": "UTC",
        "wind_speed_unit": "ms",
    }
    response = requests.get(url, params=params, timeout=60)
    if not response.ok:
        print(f"\n{name}: HTTP {response.status_code}: {response.text[:300]}")
        continue

    df = pd.DataFrame(response.json()["hourly"])
    df["time"] = pd.to_datetime(df["time"], utc=True)

    print(f"\n=== {name}: {len(df)} rows, {df.time.min()} to {df.time.max()}")
    print("Duplicate hours:", df.time.duplicated().sum())
    print("Missing %:")
    print((df.drop(columns="time").isna().mean() * 100).round(1).to_string())
    print(df.describe().loc[["min", "mean", "max"]].round(1).to_string())
