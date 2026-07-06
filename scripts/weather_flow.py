import requests
import duckdb
import pandas as pd
import subprocess
from datetime import datetime, timezone
from prefect import flow, task

CITIES = [
    {"name": "Munich",    "lat": 48.1351, "lon": 11.5820},
    {"name": "Bangkok",   "lat": 13.7563, "lon": 100.5018},
    {"name": "Reykjavik", "lat": 64.1466, "lon": -21.9426},
]

DB_PATH = "data/weather.duckdb"

@task(retries=3, retry_delay_seconds=10, log_prints=True)
def fetch_weather(city: dict) -> dict:
    """Fetch current weather for one city from Open-Meteo API."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude":      city["lat"],
        "longitude":     city["lon"],
        "current":       "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation,weather_code",
        "timezone":      "auto",
        "forecast_days": 1,
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    current = data["current"]

    record = {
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
    print(f"  {city['name']:12s} {record['temperature_c']}°C  {record['wind_speed_kmh']} km/h")
    return record

@task(log_prints=True)
def load_to_duckdb(records: list) -> int:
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
    return count

@task(log_prints=True)
def run_dbt() -> None:
    """Run dbt models and tests after each ingestion."""
    print("Running dbt...")
    result_run = subprocess.run(
        ["dbt", "run"],
        cwd="weather_dbt",
        capture_output=True,
        text=True
    )
    print(result_run.stdout)
    if result_run.returncode != 0:
        raise Exception(f"dbt run failed:\n{result_run.stderr}")

    result_test = subprocess.run(
        ["dbt", "test"],
        cwd="weather_dbt",
        capture_output=True,
        text=True
    )
    print(result_test.stdout)
    if result_test.returncode != 0:
        raise Exception(f"dbt test failed:\n{result_test.stderr}")

    print("dbt run and test completed successfully")

@flow(name="weather_pipeline", log_prints=True)
def weather_pipeline():
    """Main pipeline: fetch → load → transform → test."""
    print(f"Starting run at {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    records = [fetch_weather(city) for city in CITIES]
    load_to_duckdb(records)
    run_dbt()

if __name__ == "__main__":
    weather_pipeline()
