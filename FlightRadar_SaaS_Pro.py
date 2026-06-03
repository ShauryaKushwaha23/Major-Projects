import streamlit as st
import requests
import pandas as pd
import folium
from folium.plugins import MarkerCluster
from streamlit_folium import st_folium
import time

# =========================
# PAGE CONFIG (SAAS STYLE)
# =========================
st.set_page_config(
    page_title="FlightRadar SaaS Pro",
    page_icon="✈️",
    layout="wide"
)

# =========================
# DARK RADAR UI
# =========================
st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at top, #0b1220, #050814);
    color: white;
}

.block-container {
    padding: 1rem 2rem;
}

h1, h2, h3 {
    color: #00e5ff;
}

.card {
    background: rgba(255,255,255,0.05);
    padding: 15px;
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.1);
}
</style>
""", unsafe_allow_html=True)

st.title("✈️ FlightRadar SaaS Pro")
st.caption("Real-time aviation intelligence platform (OpenSky + Fusion Engine)")

# =========================
# SIDEBAR CONTROLS
# =========================
with st.sidebar:
    st.header("⚙️ Radar Controls")

    refresh_time = st.slider("Refresh Speed (sec)", 3, 30, 8)
    limit = st.slider("Aircraft Limit", 50, 300, 150)

    country_filter = st.text_input("Country Filter")
    flight_filter = st.text_input("Flight Callsign")

    speed_min = st.slider("Min Speed", 0, 800, 0)

    st.markdown("---")
    st.subheader("🌍 View Mode")
    view_mode = st.selectbox(
        "Region",
        ["Global", "India", "Europe", "Mumbai"]
    )

# =========================
# SAFE DATA SOURCES
# =========================
OPENSKY = "https://opensky-network.org/api/states/all"

# -------------------------
# OpenSky Fetch
# -------------------------
def fetch_opensky():
    try:
        r = requests.get(OPENSKY, headers={"User-Agent": "Mozilla/5.0"}, timeout=12)

        if r.status_code != 200:
            return None

        data = r.json()

        rows = []
        for s in data.get("states", []):
            if not s or s[5] is None or s[6] is None:
                continue

            rows.append({
                "callsign": (s[1] or "UNKNOWN").strip(),
                "country": s[2] or "Unknown",
                "lat": s[6],
                "lon": s[5],
                "alt": s[7] or 0,
                "speed": s[9] or 0,
                "heading": s[10] or 0,
                "source": "OpenSky"
            })

        return pd.DataFrame(rows)

    except:
        return None


# -------------------------
# Fallback Engine
# -------------------------
def fallback_data():
    return pd.DataFrame([
        {"callsign": "AI101", "country": "India", "lat": 19.08, "lon": 72.88, "alt": 11000, "speed": 240, "heading": 90, "source": "Fallback"},
        {"callsign": "EK500", "country": "UAE", "lat": 25.27, "lon": 55.30, "alt": 12000, "speed": 260, "heading": 120, "source": "Fallback"},
        {"callsign": "LH123", "country": "Germany", "lat": 50.11, "lon": 8.68, "alt": 9000, "speed": 210, "heading": 70, "source": "Fallback"},
    ])


# -------------------------
# DATA ENGINE (PRO LOGIC)
# -------------------------
@st.cache_data(ttl=8)
def get_flights():
    df = fetch_opensky()

    if df is None or df.empty:
        df = fallback_data()

    return df


df = get_flights()

# =========================
# FILTER ENGINE
# =========================
if country_filter:
    df = df[df["country"].str.contains(country_filter, case=False, na=False)]

if flight_filter:
    df = df[df["callsign"].str.contains(flight_filter, case=False, na=False)]

df = df[df["speed"] >= speed_min]

# Region filters
if view_mode == "India":
    df = df[(df["lat"].between(6, 37)) & (df["lon"].between(68, 98))]
elif view_mode == "Europe":
    df = df[(df["lat"].between(35, 70)) & (df["lon"].between(-10, 40))]
elif view_mode == "Mumbai":
    df = df[(df["lat"].between(18, 20.5)) & (df["lon"].between(71, 74.5))]

df = df.head(limit)

# =========================
# METRICS DASHBOARD
# =========================
col1, col2, col3 = st.columns(3)

col1.markdown(f"<div class='card'><h3>✈ Aircraft</h3><h2>{len(df)}</h2></div>", unsafe_allow_html=True)
col2.markdown(f"<div class='card'><h3>⚡ Max Speed</h3><h2>{int(df['speed'].max()) if not df.empty else 0}</h2></div>", unsafe_allow_html=True)
col3.markdown(f"<div class='card'><h3>🌍 Countries</h3><h2>{df['country'].nunique() if not df.empty else 0}</h2></div>", unsafe_allow_html=True)

# =========================
# RADAR MAP
# =========================
st.subheader("🌍 Live Radar View")

if df.empty:
    st.warning("No aircraft detected. Showing fallback radar data.")

center = [df["lat"].mean(), df["lon"].mean()]

m = folium.Map(
    location=center,
    zoom_start=4,
    tiles="CartoDB dark_matter"
)

cluster = MarkerCluster().add_to(m)

for _, row in df.iterrows():

    # speed-based radar coloring
    if row["speed"] > 300:
        color = "#ff3b3b"
    elif row["speed"] > 200:
        color = "#ffa500"
    else:
        color = "#00e5ff"

    folium.CircleMarker(
        location=[row["lat"], row["lon"]],
        radius=6,
        color=color,
        fill=True,
        fill_opacity=0.9,
        tooltip=row["callsign"],
        popup=f"""
        ✈ Callsign: {row['callsign']}<br>
        🌍 Country: {row['country']}<br>
        📍 Altitude: {int(row['alt'])} m<br>
        ⚡ Speed: {int(row['speed'])} km/h<br>
        📡 Source: {row['source']}
        """
    ).add_to(cluster)

st_folium(m, height=750, width="100%")

# =========================
# AUTO REFRESH SYSTEM
# =========================
time.sleep(refresh_time)
st.rerun()