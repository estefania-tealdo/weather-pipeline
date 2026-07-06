import requests
import duckdb
import pandas as pd
from datetime import datetime, timezone

# --- Cities to track ---
CITIES = [
    {"name": "Munich",    "lat": 48.1351, "lon": 11.5820},
    {"name": "Bangkok",   "lat": 13.7563, "lon": 100.5018},
    {"name": "Reykjavik", "lat": 64.1466, "lon": -21.9426},
]

DB_PATH = "data/weather.duckdb"

def fetch_weather(city: dict) -> dict:
    """Fetch current weather for a city from Open-Meteo API."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude":            city["lat"],
        "longitude":           city["lon"],
        "current":             "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation,weather_code",
        "timezone":            "auto",
        "forecast_days":       1,
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    current = data["current"]

    return {
        "city":             city["name"],
        "latitude":         city["lat"],
        "longitude":        city["lon"],
        "fetched_at":       datetime.now(timezone.utc).isoformat(),
        "temperature_c":    current["temperature_2m"],
        "humidity_pct":     current["relative_humidity_2m"],
        "wind_speed_kmh":   current["wind_speed_10m"],
        "precipitation_mm": current["precipitation"],
        "weather_code":     current["weather_code"],
    }

def load_to_duckdb(records: list[dict]):
    """Append weather records to DuckDB Bronze table."""
    df = pd.DataFrame(records)
    con = duckdb.connect(DB_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS raw_weather (
            city             VARCHAR,
            latitude         DOUBLE,
            longitude        DOUBLE,
            fetched_at       TIMESTAMP WITH TIME ZONE,
            temperature_c    DOUBLE,
            humidity_pct     DOUBLE,
            wind_speed_kmh   DOUBLE,
            precipitation_mm DOUBLE,
            weather_code     INTEGER
        )
    """)
    con.execute("INSERT INTO raw_weather SELECT * FROM df")
    count = con.execute("SELECT COUNT(*) FROM raw_weather").fetchone()[0]
    print(f"raw_weather now has {count:,} rows")
    con.close()

if __name__ == "__main__":
    print(f"Fetching weather at {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    records = []
    for city in CITIES:
        record = fetch_weather(city)
        records.append(record)
        print(f"  OK  {city['name']:12s} {record['temperature_c']}°C  {record['wind_speed_kmh']} km/h  {record['precipitation_mm']}mm")

    load_to_duckdb(records)
    print("Done.")
