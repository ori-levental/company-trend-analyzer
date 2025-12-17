import streamlit as st
import pandas as pd
import plotly.express as px
import os
import json
from datetime import datetime

# ייבוא המנועים שלך
from ScraperEngine.ScraperAPI import ScraperAPI
from ScraperEngine.ai_agent import AIAgent
from ScraperEngine.deep_researcher import DeepResearcher
from ScraperEngine.database_api import SupabaseClient
from data_manager.JsonDataManager import JsonDataManager

# --- Page Config ---
st.set_page_config(
    page_title="Crescendo | Strategic AI",
    page_icon="📈",
    layout="wide"
)

# ==============================================
# Custom CSS (Modern & Clean Design)
# ==============================================
st.markdown("""
    <style>
        .stApp { background-color: #F8FAFC; }
        h1, h2, h3 { color: #1E293B !important; font-family: 'Inter', sans-serif; font-weight: 700 !important; }
        p, span, label { color: #475569 !important; }

        /* Metric Cards */
        div[data-testid="metric-container"] {
            background-color: white;
            border: 1px solid #E2E8F0;
            padding: 15px 20px;
            border-radius: 12px;
            box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
        }

        /* Styled Buttons */
        .stButton > button {
            background-color: #2563EB !important;
            color: white !important;
            border-radius: 8px !important;
            padding: 0.5rem 2rem !important;
            border: none !important;
            transition: all 0.3s ease;
        }
        .stButton > button:hover {
            background-color: #1D4ED8 !important;
            transform: translateY(-1px);
        }

        /* Container card */
        .custom-card {
            background-color: white;
            padding: 25px;
            border-radius: 16px;
            border: 1px solid #E2E8F0;
            margin-bottom: 20px;
        }
    </style>
""", unsafe_allow_html=True)


# ==============================================
# Backend Initialization
# ==============================================
@st.cache_resource
def init_system():
    scraper = ScraperAPI()
    ai_agent = AIAgent()
    local_db = JsonDataManager()
    cloud_db = SupabaseClient()
    researcher = DeepResearcher(scraper, ai_agent, local_db)
    return researcher, cloud_db, local_db


researcher, cloud_db, local_db = init_system()

# ==============================================
# Header Section
# ==============================================
with st.container():
    col_title, col_status = st.columns([3, 1])
    with col_title:
        st.title("🎹 Crescendo")
        st.caption("Advanced AI Agent for Strategic Corporate Pivot Detection")
    with col_status:
        st.markdown(
            "<div style='text-align: right; padding-top: 20px;'><span style='background: #DCFCE7; color: #166534; padding: 5px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 600;'>● System Online</span></div>",
            unsafe_allow_html=True)

st.divider()

# ==============================================
# Navigation & Layout
# ==============================================
tab_dashboard, tab_archive, tab_settings = st.tabs(["🚀 Dashboard", "📂 Intelligence Archive", "⚙️ Control Panel"])

with tab_dashboard:
    m1, m2, m3, m4 = st.columns(4)
    # כאן ניתן לחבר שליפה אמיתית מה-DB לספירת חברות
    m1.metric("Monitored Entities", "Live", "Cloud Active")
    m2.metric("Critical Pivots", "Scanning", "Real-time")
    m3.metric("AI Model", "Gemini 1.5", "Stable")
    m4.metric("Session", datetime.now().strftime("%H:%M"), "Local Time")

    st.markdown("<br>", unsafe_allow_html=True)

    col_input, col_viz = st.columns([1, 2])

    with col_input:
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.subheader("New Analysis")
        target_url = st.text_input("Entity URL", placeholder="https://company.com")
        company_name = st.text_input("Company Name", placeholder="e.g. Nvidia")

        if st.button("Initiate Deep Research", use_container_width=True):
            if target_url and company_name:
                with st.status(f"🕵️‍♂️ Researching {company_name}...", expanded=True) as status:
                    st.write("Scraping internal and external sources...")
                    result = researcher.run_research(target_url, company_name)

                    if "error" not in result:
                        st.write("Syncing to Supabase Cloud...")
                        cloud_db.save_analysis(company_name, target_url, result)
                        status.update(label="Analysis Complete & Synced!", state="complete", expanded=False)
                        st.success(f"Successfully analyzed {company_name}")
                        st.json(result)
                    else:
                        status.update(label="Research Failed", state="error")
                        st.error(result["error"])
            else:
                st.warning("Please provide both URL and Company Name.")
        st.markdown('</div>', unsafe_allow_html=True)

    with col_viz:
        st.markdown('<div class="custom-card">', unsafe_allow_html=True)
        st.subheader("Market Visualization")
        # גרף דוגמה - ניתן להחליף בנתונים אמיתיים מה-JSON
        df_demo = pd.DataFrame({
            "Source": ["Internal", "LinkedIn", "News", "Crunchbase"],
            "Data Points": [45, 25, 15, 15]
        })
        fig = px.pie(df_demo, values='Data Points', names='Source', hole=.4,
                     color_discrete_sequence=["#2563EB", "#60A5FA", "#93C5FD", "#E2E8F0"])
        fig.update_layout(height=320, margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

with tab_archive:
    st.subheader("Local Snapshots")
    storage_path = "company_snapshots"
    if os.path.exists(storage_path):
        files = [f for f in os.listdir(storage_path) if f.endswith('.json')]
        if files:
            selected_file = st.selectbox("Select a company report:", files)
            with open(os.path.join(storage_path, selected_file), 'r', encoding='utf-8') as f:
                content = json.load(f)
                st.json(content)
        else:
            st.info("No local snapshots found yet.")
    else:
        st.warning("Storage folder not initialized.")

with tab_settings:
    st.subheader("System Configuration")
    st.info("Configuration is managed via the .env file in the root directory.")
    if st.button("🔄 Sync All Local Data to Cloud"):
        # כאן ניתן להפעיל את הפונקציה מתוך sync_to_cloud.py
        st.write("Starting sync process...")
        # (קריאה ללוגיקת הסינכרון)

# --- Sidebar ---
with st.sidebar:
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("### Crescendo Analytics")
    st.write("Strategic Pivot Detection")
    st.divider()
    if st.button("Clear Cache"):
        st.cache_resource.clear()
        st.rerun()
    st.caption(f"v3.5.0 | {datetime.now().year} Hackaton Edition")