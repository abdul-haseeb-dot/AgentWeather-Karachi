"""Fetch the current hour and save it to Hopsworks."""
import sys

import pandas as pd

from agentweather.data.sources import fetch_all
from agentweather.hopsworks_client import save

# A fixed list, so every row has the same shape even if a source fails
NUMBERS = [
    "temperature_c", "humidity_pct", "pressure_hpa", "wind_speed_ms",
    "wind_direction_deg", "precipitation_mm", "co", "no", "no2", "o3",
    "so2", "pm2_5", "pm10", "nh3", "aqicn_aqi", "aqi",
]

row = fetch_all()
if "temperature_c" not in row and "pm2_5" not in row:
    sys.exit("No data from OpenWeather, so nothing was saved.")

df = pd.DataFrame([row]).reindex(columns=["city", "timestamp"] + NUMBERS)
df[NUMBERS] = df[NUMBERS].astype("float64")
df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

save("raw_observations", df)
print("Saved 1 row for", df["timestamp"].iloc[0])
