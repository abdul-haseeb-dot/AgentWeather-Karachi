"""Lists the AQICN stations that match "karachi"."""
import requests

from agentweather.config import get_secret

response = requests.get(
    "https://api.waqi.info/search/",
    params={"keyword": "karachi", "token": get_secret("AQICN_TOKEN")},
    timeout=30,
)
result = response.json()

if result.get("status") != "ok":
    print("AQICN error:", result.get("data"))
elif not result["data"]:
    print("No Karachi stations found.")
else:
    for s in result["data"]:
        print(f"id: {s['uid']} | AQI: {s['aqi']} | last update: "
              f"{s['time'].get('stime')} | {s['station']['name']}")
