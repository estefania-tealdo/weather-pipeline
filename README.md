# Real-time Weather Pipeline

End-to-end data engineering pipeline that fetches live weather data for Munich, Bangkok, and Reykjavik, transforms it with dbt, and serves it in an interactive Streamlit dashboard.

## Architecture

```mermaid
flowchart LR
    A["🌍 Open-Meteo API\nfree, no key needed"] --> B["🔄 Prefect flow\nscheduled pipeline"]
    B --> C[("🦆 DuckDB\nBronze layer")]
    C --> D["dbt staging\nSilver layer"]
    D --> E["dbt mart\nGold layer"]
    E --> F["📊 Streamlit\nlive dashboard"]

    style A fill:#E6F1FB,stroke:#185FA5,color:#0C447C
    style B fill:#EEEDFE,stroke:#3C3489,color:#3C3489
    style C fill:#FAEEDA,stroke:#633806,color:#633806
    style D fill:#E1F5EE,stroke:#085041,color:#085041
    style E fill:#E1F5EE,stroke:#085041,color:#085041
    style F fill:#EAF3DE,stroke:#27500A,color:#27500A
```

## Stack

- **Python** — ingestion and orchestration
- **Prefect** — pipeline scheduling, retries, task-level logging
- **Open-Meteo API** — free weather API, no key required
- **DuckDB** — local analytical warehouse
- **dbt Core** — SQL transformations + tests
- **Streamlit + Plotly** — interactive dashboard

## Cities tracked

| City | Country | Latitude | Longitude |
|---|---|---|---|
| Munich | Germany | 48.1351 | 11.5820 |
| Bangkok | Thailand | 13.7563 | 100.5018 |
| Reykjavik | Iceland | 64.1466 | -21.9426 |

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip3 install -r requirements.txt

# Run the pipeline (fetch → load → dbt run → dbt test)
python3 scripts/weather_flow.py

# Launch dashboard
streamlit run app.py
```

## Data quality

- 4 dbt tests on mart model (unique, not_null, positive observation count)
- Task-level retries on API calls (3 retries, 10s delay)

## Known limitations

- DuckDB allows only one write connection at a time — stop the Streamlit dashboard before running the pipeline, then restart it after.

## Data model

```mermaid
erDiagram
    raw_weather {
        string city
        float latitude
        float longitude
        timestamp fetched_at
        float temperature_c
        float humidity_pct
        float wind_speed_kmh
        float precipitation_mm
        int weather_code
    }
    stg_weather {
        string city
        timestamp fetched_at
        float temperature_c
        string weather_description
    }
    mart_weather {
        string city PK
        float current_temperature_c
        float avg_temperature_c
        float min_temperature_c
        float max_temperature_c
        int observation_count
    }
```
