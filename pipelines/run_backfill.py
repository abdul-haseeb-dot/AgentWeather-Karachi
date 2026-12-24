"""Save Open-Meteo data to Hopsworks.  Example: run_backfill.py --days 365"""
import argparse

from agentweather.data.openmeteo import fetch_history
from agentweather.hopsworks_client import save

parser = argparse.ArgumentParser()
parser.add_argument("--days", type=int, default=3)
args = parser.parse_args()

df = fetch_history(args.days)
print(f"{len(df)} rows, {df.timestamp.min()} to {df.timestamp.max()}")
print("Missing values:", int(df.isna().sum().sum()))

save("history", df)
print("Sent to Hopsworks.")
