import streamlit as st
import pandas as pd
import plotly.express as px
import os
import json
from datetime import datetime

# Import your engines
from ScraperEngine.ScraperAPI import ScraperAPI
from ScraperEngine.ai_agent import AIAgent
from ScraperEngine.deep_researcher import DeepResearcher
from ScraperEngine.database_api import MongoDatabaseClient  # Adapted for MongoDB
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

        /* Buttons */
        .stButton>button {
            border-radius: 8px;
            background-color: #2563EB;
            color: white !important;
            font-weight: 600;
            border: none;
            padding: 0.5rem 1rem;
        }

        /* Analysis Result Area */
        .report-box {
            background-color: white;
            border-radius: 12px;
            padding: 25px;
            border: 1px solid #E2E8F0;
            margin-bottom: 20px;
        }
    </style>
    """, unsafe_allow_html=True)

# ==============================================
# Initialization
# ==============================================
if 'scraper' not in st.session_state:
    st.session_state.scraper = ScraperAPI()
if 'ai_agent' not in st.session_state:
    st.session_state.ai_agent = AIAgent()
if 'local_db' not in st.session_state:
    st.session_state.local_db = JsonDataManager()
if 'cloud_db' not in st.session_state:
    st.session_state.cloud_db = MongoDatabaseClient()  # Adapted for MongoDB

# Inject Cloud DB into researcher
researcher = DeepResearcher(
    st.session_state.scraper,
    st.session_state.ai_agent,
    st.session_state.local_db
)

# ==============================================
# UI Content
# ==============================================

st.title("🎹 Crescendo Strategic Researcher")
st.markdown("Automated market intelligence and strategic analysis engine.")

tab_search, tab_dashboard, tab_archive, tab_settings = st.tabs([
    "🔍 New Research", "📊 Cloud Dashboard", "📁 Local Archive", "⚙️ Settings"
])

with tab_search:
    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("Target Configuration")
        comp_name = st.text_input("Company Name", placeholder="e.g. GitHub")
        target_url = st.text_input("Primary URL", placeholder="https://company.com")

        if st.button("🚀 Initiate Deep Research"):
            if comp_name and target_url:
                with st.spinner(f"Analyzing {comp_name}... This may take a minute."):
                    result = researcher.run_research(target_url, comp_name)

                    if "error" not in result:
                        st.session_state.last_result = result
                        # Save to cloud (MongoDB)
                        st.session_state.cloud_db.save_analysis(comp_name, target_url, result)
                        st.success(f"Analysis for {comp_name} completed and synced to cloud.")
                    else:
                        st.error(f"Research failed: {result['error']}")
            else:
                st.warning("Please provide both name and URL.")

    with col2:
        st.subheader("Analysis Output")
        if 'last_result' in st.session_state:
            res = st.session_state.last_result
            st.markdown(f'<div class="report-box">', unsafe_allow_html=True)
            st.write(f"**Founders:** {res.get('founders', 'N/A')}")
            st.write(f"**Business Model:** {res.get('business_model', 'N/A')}")
            st.write(f"**Strategic Pivot:** {res.get('strategic_pivot', 'N/A')}")
            st.write(f"**Market Perception:** {res.get('market_perception', 'N/A')}")
            st.markdown('</div>', unsafe_allow_html=True)
            st.json(res)
        else:
            st.info("No research performed yet. Enter details on the left.")

with tab_dashboard:
    st.subheader("Cloud Intelligence Dashboard (MongoDB)")
    if st.button("🔄 Refresh Data from Cloud"):
        cloud_data = st.session_state.cloud_db.fetch_all_companies()
        st.session_state.cloud_data = cloud_data

    if 'cloud_data' in st.session_state and st.session_state.cloud_data:
        df = pd.DataFrame(st.session_state.cloud_data)
        st.dataframe(df[['name', 'url', 'updated_at']], width='stretch')

        selected_comp = st.selectbox("Select company to view full analysis:", df['name'].unique())
        if selected_comp:
            comp_details = next(item for item in st.session_state.cloud_data if item["name"] == selected_comp)
            st.write(f"### {selected_comp} Strategic Profile")
            st.json(comp_details['content'])
    else:
        st.info("No data found in cloud. Try running research or syncing local data.")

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
    if st.button("🔄 Sync All Local Data to MongoDB Cloud"):
        # Call sync logic from sync_to_cloud.py here if needed
        from sync_to_cloud import run_bulk_sync

        with st.spinner("Syncing..."):
            run_bulk_sync()
        st.success("Sync completed!")

# --- Sidebar ---
with st.sidebar:
    st.image(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logo.jpeg'), width=150)
    st.title("Crescendo v2.5")
    st.markdown("---")
    st.write("Logged in as: **Analyst**")
    st.write(f"System Time: {datetime.now().strftime('%H:%M')}")
