import streamlit as st
import requests
import pandas as pd
import folium
from streamlit_folium import st_folium

st.set_page_config(
    page_title="Live Aeroplane Tracker",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ Live Aeroplane Tracker")
st.write("Track live airplanes using OpenSky API")

# Sidebar settings
st.sidebar.header("Settings")

refresh_rate = st.sidebar.slider(
    "Refresh every (seconds)",
    5,
    30,
    10
)

show_limit = st.sidebar.slider(
    "Number of planes to display",
    10,
    200,
    50
)

country_filter = st.sidebar.text_input(
    "Filter by country (optional)"
)

# OpenSky API endpoint
URL = "https://opensky-network.org/api/states/all"


@st.cache_data(ttl=5)
def get_plane_data():
    try:
        response = requests.get(URL, timeout=10)
        data = response.json()

        planes = []

        if data and data.get("states"):
            for state in data["states"]:
                if state[5] is not None and state[6] is not None:

                    plane = {
                        "icao24": state[0],
                        "callsign": state[1].strip() if state[1] else "Unknown",
                        "country": state[2],
                        "longitude": state[5],
                        "latitude": state[6],
                        "altitude": state[7],
                        "velocity": state[9],
                        "heading": state[10]
                    }

                    planes.append(plane)

        return pd.DataFrame(planes)

    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return pd.DataFrame()


df = get_plane_data()

if not df.empty:

    if country_filter:
        df = df[
            df["country"]
            .str.contains(country_filter, case=False, na=False)
        ]

    df = df.head(show_limit)

    # Center map
    center_lat = df["latitude"].mean()
    center_lon = df["longitude"].mean()

    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=3
    )

    for _, row in df.iterrows():
        popup_text = f"""
        <b>Callsign:</b> {row['callsign']}<br>
        <b>Country:</b> {row['country']}<br>
        <b>Altitude:</b> {row['altitude']} m<br>
        <b>Speed:</b> {row['velocity']} m/s<br>
        <b>Heading:</b> {row['heading']}
        """

        folium.Marker(
            location=[row["latitude"], row["longitude"]],
            popup=popup_text,
            tooltip=row["callsign"],
            icon=folium.Icon(icon="plane", prefix="fa")
        ).add_to(m)

    st.subheader("🌍 Live Flight Map")

    st_folium(
        m,
        width=1200,
        height=600
    )

    st.subheader("📊 Live Flight Data")
    st.dataframe(df)

else:
    st.warning("No flight data found.")

st.caption(
    f"Auto-refresh every {refresh_rate} seconds"
)