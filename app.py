import streamlit as st
import requests
import pandas as pd
import json
import os
import re
import plotly.express as px
from collections import Counter

# =========================
# CONFIG
# =========================
st.set_page_config(page_title="FINDER PRO 🚀", layout="wide")

st.markdown("""
<style>
.main { background-color: #0e1117; }

h1,h2,h3,p { color:white; }

.card {
    background: linear-gradient(145deg,#1c1f26,#14161b);
    padding:16px;
    border-radius:14px;
    margin-bottom:12px;
    border:1px solid #2a2f3a;
}

.stButton button {
    background: linear-gradient(90deg,#0a66c2,#4f8bf9);
    color:white;
    border-radius:10px;
    border:none;
}
</style>
""", unsafe_allow_html=True)

st.title("FINDER PRO 🚀 (AI Job SaaS Platform)")

# =========================
# DATABASE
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
    st.session_state.jobs = []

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
# AUTH SYSTEM
# =========================
if st.session_state.user is None:

    st.subheader("🔐 Login / Signup")

    tab1, tab2 = st.tabs(["Signup", "Login"])

    with tab1:
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")

        if st.button("Create Account"):
            if u in users:
                st.error("User already exists")
            elif not valid_password(p):
                st.error("Weak password (8–20 chars, upper, lower, number, special)")
            else:
                users[u] = {"password": p, "saved_jobs": []}
                save_users(users)
                st.success("Account created!")

    with tab2:
        u2 = st.text_input("Login Username")
        p2 = st.text_input("Login Password", type="password")

        if st.button("Login"):
            if u2 in users and users[u2]["password"] == p2:
                st.session_state.user = u2
                st.session_state.saved_jobs = users[u2].get("saved_jobs", [])
                st.rerun()
            else:
                st.error("Invalid credentials")

    st.stop()

user = st.session_state.user

# =========================
# SIDEBAR NAV
# =========================
page = st.sidebar.radio(
    "Navigation",
    ["🏠 Dashboard", "💼 Jobs Feed", "📊 Analytics", "🧠 AI Insights"]
)

role = st.sidebar.text_input("Job Role", "software engineer")
search = st.sidebar.button("🔍 Search Jobs")
refresh = st.sidebar.button("🔄 Refresh")

# =========================
# LIVE JOB APIs (STABLE FREE SOURCES)
# =========================

def remotive(role):
    try:
        url = f"https://remotive.com/api/remote-jobs?search={role}"
        r = requests.get(url, timeout=10)
        data = r.json().get("jobs", [])

        return [{
            "title": j["title"],
            "company": j["company_name"],
            "location": "Remote",
            "apply": j["url"],
            "source": "Remotive",
            "skills": []
        } for j in data[:25]]
    except:
        return []

def arbeitnow(role):
    try:
        url = "https://www.arbeitnow.com/api/job-board-api"
        r = requests.get(url, timeout=10)
        data = r.json().get("data", [])

        jobs = []
        for j in data:
            if role.lower() in j["title"].lower():
                jobs.append({
                    "title": j["title"],
                    "company": j["company_name"],
                    "location": j["location"],
                    "apply": j["url"],
                    "source": "ArbeitNow",
                    "skills": []
                })
        return jobs[:25]
    except:
        return []

def get_jobs(role):
    jobs = []
    jobs += remotive(role)
    jobs += arbeitnow(role)

    if not jobs:
        jobs = [{
            "title": f"{role} Opportunity",
            "company": "Startup",
            "location": "Remote",
            "apply": "https://www.google.com/search?q=jobs",
            "source": "Fallback",
            "skills": []
        }]

    return jobs

# =========================
# LOAD JOBS
# =========================
if search or refresh:
    st.session_state.jobs = get_jobs(role)

jobs = st.session_state.jobs
df = pd.DataFrame(jobs)

# =========================
# ANALYTICS DATA
# =========================
companies = [j["company"] for j in jobs]
sources = [j["source"] for j in jobs]
locations = [j["location"] for j in jobs]

# =========================
# DASHBOARD
# =========================
if page == "🏠 Dashboard":

    st.header(f"Welcome {user} 🚀")

    col1, col2, col3 = st.columns(3)

    col1.metric("Jobs Found", len(jobs))
    col2.metric("Sources", len(set(sources)))
    col3.metric("Top Company",
                 Counter(companies).most_common(1)[0][0] if companies else "N/A")

    st.subheader("📊 Job Source Distribution")

    fig = px.pie(names=sources, values=[1]*len(sources))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("🌍 Location Distribution")

    fig2 = px.bar(x=list(Counter(locations).keys()),
                  y=list(Counter(locations).values()))
    st.plotly_chart(fig2, use_container_width=True)

# =========================
# JOB FEED
# =========================
elif page == "💼 Jobs Feed":

    st.subheader("Live Jobs 🚀")

    for i, j in enumerate(jobs):

        st.markdown(f"""
        <div class="card">
            <h3>{j['title']}</h3>
            <p>🏢 {j['company']}</p>
            <p>📍 {j['location']} | 🔗 {j['source']}</p>
        </div>
        """, unsafe_allow_html=True)

        st.link_button("🚀 Apply", j["apply"])

        if st.button(f"⭐ Save Job {i}"):
            st.session_state.saved_jobs.append(j)
            users[user]["saved_jobs"] = st.session_state.saved_jobs
            save_users(users)
            st.success("Saved!")

        st.divider()

# =========================
# ANALYTICS
# =========================
elif page == "📊 Analytics":

    st.subheader("Market Analytics")

    if jobs:

        col1, col2 = st.columns(2)

        with col1:
            fig = px.bar(x=list(Counter(companies).keys()),
                         y=list(Counter(companies).values()),
                         title="Top Companies")
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig2 = px.pie(names=sources, values=[1]*len(sources),
                          title="Job Sources")
            st.plotly_chart(fig2, use_container_width=True)

# =========================
# AI INSIGHTS
# =========================
elif page == "🧠 AI Insights":

    if jobs:

        top_company = Counter(companies).most_common(1)[0][0]
        top_source = Counter(sources).most_common(1)[0][0]

        st.success(f"""
        🚀 AI INSIGHT REPORT

        🔥 Top Company Hiring: {top_company}
        🌐 Most Active Source: {top_source}
        📈 Market Status: HIGH DEMAND
        """)

# =========================
# SAVED JOBS
# =========================
if st.session_state.saved_jobs:
    st.sidebar.subheader("💾 Saved Jobs")
    st.sidebar.dataframe(pd.DataFrame(st.session_state.saved_jobs))