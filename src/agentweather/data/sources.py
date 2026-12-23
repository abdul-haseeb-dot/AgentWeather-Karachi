"""Gets the latest data from OpenWeather (free plan) and AQICN."""
from datetime import datetime, timedelta, timezone

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from agentweather.config import CONFIG, get_secret

LAT = CONFIG["location"]["latitude"]
LON = CONFIG["location"]["longitude"]
OW = "https://api.openweathermap.org/data/2.5"


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=8), reraise=True)
def _get(url, params):
    response = requests.get(url, params=params, timeout=30)
    if not response.ok:
        # Do not print the full address: it contains the secret key
        raise RuntimeError(f"Request failed with code {response.status_code}")
    return response.json()


def fetch_weather():
    d = _get(f"{OW}/weather", {"lat": LAT, "lon": LON, "units": "metric",
                              "appid": get_secret("OPENWEATHER_API_KEY")})
    return {
        "temperature_c": d["main"]["temp"],
        "humidity_pct": d["main"]["humidity"],
        "pressure_hpa": d["main"]["pressure"],
        "wind_speed_ms": d["wind"]["speed"],
        "wind_direction_deg": d["wind"].get("deg"),
        "precipitation_mm": d.get("rain", {}).get("1h", 0.0),
    }


def fetch_pollution():
    d = _get(f"{OW}/air_pollution", {"lat": LAT, "lon": LON,
                                    "appid": get_secret("OPENWEATHER_API_KEY")})
    return d["list"][0]["components"]  # pm2_5, pm10, no2, o3, so2, co ...


def fetch_aqicn():
    """Karachi US Consulate station. Old readings are ignored."""
    d = _get("https://api.waqi.info/feed/@11790/",
             {"token": get_secret("AQICN_TOKEN")})
    if d.get("status") != "ok":
        raise RuntimeError(f"AQICN error: {d.get('data')}")
    aqi = d["data"]["aqi"]
    seen = d["data"]["time"].get("iso")
    fresh = bool(seen) and (
        datetime.now(timezone.utc) - datetime.fromisoformat(seen) < timedelta(hours=3))
    ok = fresh and isinstance(aqi, (int, float))
    return {"aqicn_aqi": aqi if ok else None}


# US EPA tables: (low amount, high amount, low AQI, high AQI)
PM25 = [(0, 9.0, 0, 50), (9.1, 35.4, 51, 100), (35.5, 55.4, 101, 150),
        (55.5, 125.4, 151, 200), (125.5, 225.4, 201, 300), (225.5, 325.4, 301, 500)]
PM10 = [(0, 54, 0, 50), (55, 154, 51, 100), (155, 254, 101, 150),
        (255, 354, 151, 200), (355, 424, 201, 300), (425, 604, 301, 500)]


def _sub_index(amount, table):
    for low, high, aqi_low, aqi_high in table:
        if amount <= high:
            return round((aqi_high - aqi_low) / (high - low) * (amount - low) + aqi_low)
    return 500


def us_aqi(pm2_5, pm10):
    """Estimate from one hour of data (the official AQI uses longer averages)."""
    return max(_sub_index(int(pm2_5 * 10) / 10, PM25), _sub_index(int(pm10), PM10))


def fetch_all():
    """One row for the current hour. A broken source is skipped, not fatal."""
    hour = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    row = {"city": CONFIG["location"]["city"], "timestamp": hour.isoformat()}
    for fetch in (fetch_weather, fetch_pollution, fetch_aqicn):
        try:
            row.update(fetch())
        except Exception as error:
            print(f"{fetch.__name__} failed: {type(error).__name__}")
    if "pm2_5" in row and "pm10" in row:
        row["aqi"] = us_aqi(row["pm2_5"], row["pm10"])
    return row


if __name__ == "__main__":
    for name, value in fetch_all().items():
        print(f"{name}: {value}")
