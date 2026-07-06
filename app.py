import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Weather Pipeline Dashboard",
    page_icon="🌤️",
    layout="wide"
)

@st.cache_resource
def get_connection():
    return duckdb.connect("data/weather.duckdb", read_only=True)

con = get_connection()

@st.cache_data(ttl=300)
def run_query(query: str) -> pd.DataFrame:
    return con.execute(query).fetchdf()

st.title("🌤️ Real-time Weather Pipeline")
st.caption("Munich · Bangkok · Reykjavik — updated every pipeline run")

st.divider()

# --- Current conditions ---
st.subheader("Current Conditions")

current = run_query("""
    SELECT
        city,
        current_temperature_c,
        current_humidity_pct,
        current_wind_speed_kmh,
        current_precipitation_mm,
        current_weather_description,
        observation_count,
        last_updated_at
    FROM main.mart_weather
    ORDER BY city
""")

cols = st.columns(3)
for i, row in current.iterrows():
    with cols[i]:
        st.metric(row["city"], f"{row['current_temperature_c']}°C", row["current_weather_description"])
        st.caption(f"💧 {row['current_humidity_pct']}%  💨 {row['current_wind_speed_kmh']} km/h  🌧️ {row['current_precipitation_mm']}mm")
        st.caption(f"Last updated: {str(row['last_updated_at'])[:16]}")

st.divider()

# --- Temperature trends ---
st.subheader("Temperature Over Time")

history = run_query("""
    SELECT
        city,
        fetched_at,
        temperature_c,
        humidity_pct,
        wind_speed_kmh,
        weather_description
    FROM main.stg_weather
    ORDER BY fetched_at
""")

fig = px.line(
    history,
    x="fetched_at",
    y="temperature_c",
    color="city",
    markers=True,
    labels={"fetched_at": "Time (UTC)", "temperature_c": "Temperature (°C)", "city": "City"}
)
fig.update_layout(height=400)
st.plotly_chart(fig, use_container_width=True)

st.divider()

# --- Stats comparison ---
st.subheader("Historical Stats")

stats = run_query("""
    SELECT
        city,
        avg_temperature_c,
        min_temperature_c,
        max_temperature_c,
        avg_humidity_pct,
        avg_wind_speed_kmh,
        total_precipitation_mm,
        observation_count
    FROM main.mart_weather
    ORDER BY city
""")

st.dataframe(
    stats.rename(columns={
        "city": "City",
        "avg_temperature_c": "Avg Temp (°C)",
        "min_temperature_c": "Min Temp (°C)",
        "max_temperature_c": "Max Temp (°C)",
        "avg_humidity_pct": "Avg Humidity (%)",
        "avg_wind_speed_kmh": "Avg Wind (km/h)",
        "total_precipitation_mm": "Total Precip (mm)",
        "observation_count": "Observations"
    }),
    use_container_width=True,
    hide_index=True
)
