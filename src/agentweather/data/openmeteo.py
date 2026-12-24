"""Past and recent hourly data from Open-Meteo (model estimates, no key)."""
from datetime import datetime, timedelta, timezone

import pandas as pd
import requests

from agentweather.config import CONFIG

LOC = CONFIG["location"]


def _fetch(url, columns, start, end):
    """columns maps Open-Meteo names to our names."""
    response = requests.get(url, timeout=60, params={
        "latitude": LOC["latitude"], "longitude": LOC["longitude"],
        "start_date": start, "end_date": end, "hourly": ",".join(columns),
        "timezone": "UTC", "wind_speed_unit": "ms",
    })
    response.raise_for_status()
    return pd.DataFrame(response.json()["hourly"]).rename(columns=columns)


def fetch_history(days):
    """One row per hour, from `days` ago up to the current hour."""
    now = datetime.now(timezone.utc)
    start = (now - timedelta(days=days)).date().isoformat()
    end = now.date().isoformat()

    weather = _fetch(
        "https://historical-forecast-api.open-meteo.com/v1/forecast",
        {"temperature_2m": "temperature_c", "relative_humidity_2m": "humidity_pct",
         "precipitation": "precipitation_mm", "wind_speed_10m": "wind_speed_ms",
         "wind_direction_10m": "wind_direction_deg"}, start, end)
    air = _fetch(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        {"us_aqi": "aqi", "pm2_5": "pm2_5", "pm10": "pm10",
         "uv_index": "uv_index"}, start, end)

    df = weather.merge(air, on="time", how="inner")
    df["timestamp"] = pd.to_datetime(df.pop("time"), utc=True)
    df = df[df["timestamp"] <= now]  # drop future (forecast) hours

    numbers = [c for c in df.columns if c != "timestamp"]
    df[numbers] = df[numbers].astype("float64")
    df.insert(0, "city", LOC["city"])
    return df.reset_index(drop=True)
