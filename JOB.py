import streamlit as st
import requests
import pandas as pd
import random
import plotly.express as px
import json
import os
import re
from collections import Counter

# =========================
# CONFIG
# =========================
st.set_page_config(page_title="FINDER", layout="wide")

st.markdown("""
<style>
.main { background-color: #0e1117; }

h1,h2,h3,p { color:white; }

.card {
    background:#1c1f26;
    padding:16px;
    border-radius:12px;
    margin-bottom:10px;
    border:1px solid #2a2f3a;
}

.stButton button {
    background: linear-gradient(90deg,#0a66c2,#4f8bf9);
    color:white;
    border-radius:10px;
}
</style>
""", unsafe_allow_html=True)

st.title("FINDER 🚀")

# =========================
# DATABASE (JSON STORAGE)
# =========================
DB = "users.json"

def load_users():
    if os.path.exists(DB):
        with open(DB, "r") as f:
            return json.load(f)
    return {}

def save_users(data):
    with open(DB, "w") as f:
        json.dump(data, f)

users = load_users()

# =========================
# SESSION STATE
# =========================
if "user" not in st.session_state:
    st.session_state.user = None

if "jobs" not in st.session_state:
    st.session_state.jobs = None

if "saved_jobs" not in st.session_state:
    st.session_state.saved_jobs = []

# =========================
# PASSWORD VALIDATION
# =========================
def valid_password(p):
    return (
        8 <= len(p) <= 20 and
        re.search(r"[A-Z]", p) and
        re.search(r"[a-z]", p) and
        re.search(r"[0-9]", p) and
        re.search(r"[!@#$%^&*]", p)
    )

# =========================
# AUTH SYSTEM (SIGNUP FIRST)
# =========================
if st.session_state.user is None:

    st.subheader("Create Account First 👇")

    tab1, tab2 = st.tabs(["Signup", "Login"])

    with tab1:
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")

        if st.button("Sign Up"):

            if u in users:
                st.error("User already exists")

            elif not valid_password(p):
                st.error("Password must be 8–20 chars, include upper, lower, number, special char")

            else:
                users[u] = {"password": p, "saved_jobs": []}
                save_users(users)
                st.success("Account created! Now login.")

    with tab2:
        u2 = st.text_input("Login Username")
        p2 = st.text_input("Login Password", type="password")

        if st.button("Login"):

            if u2 in users and users[u2]["password"] == p2:
                st.session_state.user = u2
                st.session_state.saved_jobs = users[u2].get("saved_jobs", [])
                st.success("Login successful 🚀")
                st.rerun()
            else:
                st.error("Invalid credentials")

    st.stop()

# =========================
# USER
# =========================
user = st.session_state.user

# =========================
# SIDEBAR
# =========================
page = st.sidebar.radio(
    "Navigation",
    ["🏠 Dashboard", "💼 Job Feed", "📊 Analytics", "🧠 AI Insights"]
)

job_role = st.sidebar.text_input("Job Role", "Data Analyst")
location = st.sidebar.text_input("Location", "India")
run = st.sidebar.button("Search Jobs 🔍")

# =========================
# LIVE API (JSEARCH)
# =========================
API_KEY = "YOUR_RAPIDAPI_KEY"

HEADERS = {
    "X-RapidAPI-Key": API_KEY,
    "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
}

def fetch_live_jobs(role, location, force=False):

    key = f"{role}_{location}"

    if not force and key in st.session_state:
        return st.session_state[key]

    url = "https://jsearch.p.rapidapi.com/search"

    params = {
        "query": f"{role} in {location}",
        "page": "1"
    }

    try:
        res = requests.get(url, headers=HEADERS, params=params, timeout=10)
        data = res.json().get("data", [])

        jobs = []

        for j in data:
            jobs.append({
                "title": j.get("job_title"),
                "company": j.get("employer_name"),
                "city": j.get("job_city"),
                "salary": j.get("job_salary") or "Not disclosed",
                "skills": j.get("job_required_skills") or [],
                "desc": j.get("job_description"),
                "apply": j.get("job_apply_link") or j.get("job_google_link")
            })

        st.session_state[key] = jobs
        return jobs

    except:
        return []

# =========================
# FALLBACK
# =========================
def fallback(role):
    return [{
        "title": f"{role} Role",
        "company": "Startup Mode",
        "city": "Remote",
        "salary": "N/A",
        "skills": ["communication", "problem solving"],
        "apply": "https://www.google.com/search?q=jobs+apply"
    }]

# =========================
# LOAD JOBS
# =========================
if run:
    st.session_state.jobs = fetch_live_jobs(job_role, location)

if st.sidebar.button("🔄 Refresh Live Jobs"):
    st.session_state.jobs = fetch_live_jobs(job_role, location, force=True)

jobs = st.session_state.jobs or []

if not jobs:
    st.warning("No live data — showing fallback")
    jobs = fallback(job_role)

df = pd.DataFrame(jobs)

# =========================
# ANALYTICS DATA
# =========================
all_skills = []
cities = []

for j in jobs:
    all_skills += j.get("skills", [])
    cities.append(j.get("city"))

# =========================
# DASHBOARD
# =========================
if page == "🏠 Dashboard":

    st.title(f"Welcome {user} 👋")

    col1, col2, col3 = st.columns(3)

    col1.metric("Jobs", len(df))
    col2.metric("Top Skill", Counter(all_skills).most_common(1)[0][0] if all_skills else "N/A")
    col3.metric("Top City", Counter(cities).most_common(1)[0][0] if cities else "N/A")

    fig = px.bar(
        x=list(Counter(all_skills).keys()),
        y=list(Counter(all_skills).values()),
        color=list(Counter(all_skills).values()),
        color_continuous_scale="Viridis"
    )

    st.plotly_chart(fig, use_container_width=True)

# =========================
# JOB FEED
# =========================
elif page == "💼 Job Feed":

    st.subheader("Live Job Feed 🚀")

    for i, row in df.iterrows():

        st.markdown(f"""
        <div class="card">
            <h4>{row['title']} — {row['company']}</h4>
            <p>📍 {row['city']} | 💰 {row['salary']}</p>
            <p>🧠 {row['skills']}</p>
        </div>
        """, unsafe_allow_html=True)

        st.link_button("🚀 Apply Now", row["apply"])

        if st.button(f"⭐ Save {i}"):
            st.session_state.saved_jobs.append(row.to_dict())
            users[user]["saved_jobs"] = st.session_state.saved_jobs
            save_users(users)
            st.success("Saved!")

# =========================
# ANALYTICS
# =========================
elif page == "📊 Analytics":

    st.subheader("Market Analytics")

    if cities:
        fig = px.pie(names=list(Counter(cities).keys()),
                     values=list(Counter(cities).values()),
                     hole=0.4)
        st.plotly_chart(fig)

# =========================
# AI INSIGHTS
# =========================
elif page == "🧠 AI Insights":

    if all_skills:
        top_skill = Counter(all_skills).most_common(1)[0][0]

        st.success(f"""
        🚀 AI Insight Report

        ✔ Top Skill: {top_skill}
        ✔ Market Demand: HIGH
        ✔ Recommendation: Build projects in {top_skill}
        """)

# =========================
# SAVED JOBS
# =========================
if st.session_state.saved_jobs:
    st.sidebar.subheader("💾 Saved Jobs")
    st.sidebar.dataframe(pd.DataFrame(st.session_state.saved_jobs))