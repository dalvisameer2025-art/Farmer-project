from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="NYC Taxi Analytics",
    page_icon="🚕",
    layout="wide",
)

# Database location
PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "clean" / "taxi.duckdb"

st.title("NYC Yellow Taxi Analytics Dashboard")
st.caption("October 2026 | DuckDB + Streamlit")

if not DB_PATH.exists():
    st.error("Database not found. Run ingestion and validation first.")
    st.stop()


@st.cache_data(ttl=300)
def run_query(query):
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        return con.execute(query).df()


# Sidebar
st.sidebar.header("Dashboard Information")
st.sidebar.write("Dataset: NYC Yellow Taxi")
st.sidebar.write("Source: NYC TLC")
st.sidebar.write("Database: DuckDB")

# Summary metrics
summary = run_query("""
    SELECT
        COUNT(*) AS total_trips,
        SUM(total_amount) AS total_revenue,
        AVG(trip_distance) AS avg_distance,
        AVG(fare_amount) AS avg_fare
    FROM valid_trips
""").iloc[0]

total_loaded = run_query(
    "SELECT COUNT(*) AS count FROM taxi_trips"
).iloc[0]["count"]

quarantined = run_query(
    "SELECT COUNT(*) AS count FROM quarantined_trips"
).iloc[0]["count"]

st.subheader("Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Valid Trips", f"{int(summary['total_trips']):,}")
col2.metric("Total Revenue", f"${summary['total_revenue']:,.2f}")
col3.metric("Average Distance", f"{summary['avg_distance']:.2f} miles")
col4.metric("Average Fare", f"${summary['avg_fare']:.2f}")

# Data quality
st.subheader("Data Quality Overview")

quality_df = pd.DataFrame({
    "Category": ["Valid", "Quarantined"],
    "Records": [
        int(total_loaded - quarantined),
        int(quarantined),
    ],
}).set_index("Category")

st.bar_chart(quality_df)

# Hourly demand
st.subheader("Taxi Demand by Hour")

hourly_df = run_query("""
    SELECT
        EXTRACT(HOUR FROM tpep_pickup_datetime) AS hour,
        COUNT(*) AS trips
    FROM valid_trips
    GROUP BY hour
    ORDER BY hour
""")

st.line_chart(hourly_df.set_index("hour"))

# Pickup locations
st.subheader("Top 10 Pickup Locations")

locations_df = run_query("""
    SELECT
        COALESCE(z.Zone, 'Unknown') AS pickup_zone,
        COUNT(*) AS trips
    FROM valid_trips t
    LEFT JOIN taxi_zones z
        ON t.PULocationID = z.LocationID
    GROUP BY pickup_zone
    ORDER BY trips DESC
    LIMIT 10
""")

st.bar_chart(locations_df.set_index("pickup_zone"))

# Quarantine analysis
st.subheader("Quarantined Records by Reason")

reasons_df = run_query("""
    SELECT
        quarantine_reason,
        COUNT(*) AS records
    FROM quarantined_trips
    GROUP BY quarantine_reason
    ORDER BY records DESC
""")

st.dataframe(reasons_df, width="stretch")

# Footer
st.divider()
st.caption(
    "NYC Taxi Data Engineering Project | "
    "Data ingestion, validation and analytics"
)