import streamlit as st
import pandas as pd
import plotly.express as px
import os
import json
import glob
import time
import base64
from datetime import datetime


class DashboardUI:
    def __init__(self, data_manager):
        """
        Initialize UI with Excellence Trade theme + Fixed Logo (YouTube style)
        """
        self.db = data_manager

        # Page Setup
        st.set_page_config(
            layout="wide",
            page_title="SignalCap",
            initial_sidebar_state="collapsed"
        )

        # Navigation State
        if 'page' not in st.session_state:
            st.session_state.page = 'dashboard'

        # Inject CSS
        self._inject_corporate_css()

    def _get_image_as_base64(self, path):
        """
        Helper function to convert an image file to base64 string
        so it can be embedded in HTML/CSS.
        """
        if not os.path.exists(path):
            return ""
        with open(path, "rb") as f:
            data = f.read()
        return base64.b64encode(data).decode()

    def _inject_corporate_css(self):
        """
        CSS for Navy Blue/White theme + Sticky Logo & Nav.
        """
        st.markdown(
            """
            <style>
            @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap');

            /* Global Font */
            html, body, [class*="css"]  {
                font-family: 'Roboto', sans-serif;
                color: #333333;
            }

            /* Background - Light Blue */
            .stApp {
                background-color: #e6f0ff; 
            }

            /* Add padding to top so content isn't hidden behind the fixed header */
            .block-container {
                padding-top: 5rem !important;
            }

            /* Hide Streamlit Header */
            #MainMenu {visibility: hidden;}
            header {visibility: hidden;}

            /* --- 1. Fixed Logo (Top Left) --- */
            div.fixed-logo {
                position: fixed;
                top: 10px;
                left: 20px;
                z-index: 999999;
                height: 50px;
                display: flex;
                align-items: center;
            }
            div.fixed-logo img {
                height: 50px; /* Adjust height as needed */
                width: auto;
            }

            /* --- 2. Fixed Nav Button (Shifted Right) --- */
            div.fixed-nav {
                position: fixed;
                top: 18px;       /* Aligned with logo center */
                left: 240px;     /* Shifted right to make room for logo */
                z-index: 999999;
            }

            div.fixed-nav button {
                background-color: #003366 !important; 
                color: white !important;
                border: none !important;
                border-radius: 4px !important;
                padding: 0.5rem 1.2rem !important;
                font-weight: 500 !important;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                box-shadow: 0 2px 5px rgba(0,0,0,0.2) !important;
                transition: background 0.3s;
                height: 40px;
            }
            div.fixed-nav button:hover {
                background-color: #002244 !important;
            }

            /* --- Metrics Cards --- */
            [data-testid="stMetric"] {
                background-color: white;
                border-left: 5px solid #003366;
                border-radius: 4px;
                padding: 15px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            }
            [data-testid="stMetricValue"] {
                color: #003366;
                font-weight: 700;
            }

            /* --- Tables & Charts --- */
            [data-testid="stDataFrame"] {
                border: 1px solid #e0e0e0;
                background-color: white;
            }
            </style>
            """,
            unsafe_allow_html=True
        )

    # --- Data Logic ---
    def _get_real_data(self):
        json_files = glob.glob(os.path.join(self.db.storage_folder, "*.json"))
        data = []
        for file_path in json_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    snapshots = json.load(f)
                if snapshots:
                    last_snap = snapshots[-1]
                    company_name = os.path.basename(file_path).replace(".json", "").replace("_", " ")
                    snap_time = datetime.fromisoformat(last_snap['timestamp'])
                    content = last_snap.get('content', '')
                    data.append({
                        "company": company_name,
                        "timestamp": snap_time,
                        "url": last_snap.get('url', '#'),
                        "type": last_snap.get('tag', 'General'),
                        "content_preview": content[:80] + "...",
                        "full_content": content,
                        "severity": "High" if "Pivot" in content or "Bankruptcy" in content else "Low"
                    })
            except:
                pass

        df = pd.DataFrame(data)
        if not df.empty:
            df = df.sort_values(by="timestamp", ascending=False)
        return df

    # --- Popup ---
    @st.dialog("Detailed Analysis")
    def _show_popup_details(self, row_data):
        st.caption(f"Timestamp: {row_data['timestamp']}")
        c1, c2 = st.columns([1, 2])
        with c1:
            st.metric("Severity", row_data['severity'])
            st.text(f"Type: {row_data['type']}")
            st.link_button("Visit Website", row_data['url'])
        with c2:
            st.subheader("Summary")
            st.write(row_data['content_preview'])
            with st.expander("Full Raw Text"):
                st.code(row_data['full_content'], language='text')

    # --- Render Header (Logo + Nav) ---
    def _render_header(self, current_page):
        """
        Renders the Fixed Logo and the appropriate Nav Button
        """
        # 1. Logo Injection
        logo_path = "logo.png"  # וודא שהקובץ קיים בשם הזה!
        logo_b64 = self._get_image_as_base64(logo_path)

        # אם אין תמונה, נציג טקסט חלופי, אבל אם יש - נציג את הלוגו
        if logo_b64:
            st.markdown(
                f"""
                <div class="fixed-logo">
                    <img src="data:image/png;base64,{logo_b64}" alt="SignalCap Logo">
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            # Fallback text if image missing
            st.markdown('<div class="fixed-logo"><h2 style="color:#003366; margin:0;">SignalCap</h2></div>',
                        unsafe_allow_html=True)

        # 2. Nav Button Injection
        btn_text = "Manage Portfolio" if current_page == 'dashboard' else "Back to Dashboard"
        next_page = 'settings' if current_page == 'dashboard' else 'dashboard'

        st.markdown('<div class="fixed-nav">', unsafe_allow_html=True)
        if st.button(btn_text, key=f"nav_btn_{current_page}"):
            st.session_state.page = next_page
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Dashboard View ---
    def _render_dashboard(self):

        # Render Fixed Header
        self._render_header('dashboard')

        # Main Content Header
        col_space, col_title, col_live = st.columns([1, 6, 2])

        with col_title:
            st.title("Market Intelligence")  # Shortened title to fit nicely

        with col_live:
            st.write("")
            is_live = st.toggle("Live Mode", value=False)
            if is_live:
                time.sleep(5)
                st.rerun()

        st.markdown("---")

        # Data Loading
        df = self._get_real_data()

        # Metrics
        k1, k2, k3 = st.columns(3)
        num = len(df) if not df.empty else 0
        crit = len(df[df['severity'] == 'High']) if not df.empty else 0

        k1.metric("Active Targets", num)
        k2.metric("24h Updates", num * 2)
        k3.metric("Critical Alerts", crit)

        if df.empty:
            st.info("System is empty. Go to Manage Portfolio to add targets.")
            return

        # Content
        st.write("")
        c_chart, c_table = st.columns([1, 2])

        with c_chart:
            st.subheader("Timeline")
            fig = px.scatter(
                df, x="timestamp", y="company",
                color="severity", size_max=12,
                color_discrete_map={"High": "#d32f2f", "Low": "#1976d2"},
                height=350
            )
            fig.update_layout(
                margin=dict(l=0, r=0, t=30, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Roboto", color="#333"),
                xaxis_title="Time",
                yaxis_title=""
            )
            fig.update_xaxes(tickangle=0)
            st.plotly_chart(fig, use_container_width=True)

        with c_table:
            st.subheader("Live Feed")
            column_config = {
                "company": st.column_config.TextColumn("Company", width="medium"),
                "timestamp": st.column_config.DatetimeColumn("Time", format="HH:mm DD/MM"),
                "type": "Event Type",
                "severity": st.column_config.TextColumn("Severity"),
                "content_preview": st.column_config.TextColumn("Summary", width="large"),
                "url": None, "full_content": None
            }
            event = st.dataframe(
                df,
                on_select="rerun",
                selection_mode="single-row",
                use_container_width=True,
                column_config=column_config,
                hide_index=True,
                height=350
            )

        if len(event.selection.rows) > 0:
            self._show_popup_details(df.iloc[event.selection.rows[0]])

    # --- Settings View ---
    def _render_settings(self):

        # Render Fixed Header
        self._render_header('settings')

        st.write("")
        st.write("")
        st.title("System Configuration")
        st.markdown("---")

        c_add, c_list = st.columns([1, 1], gap="large")

        with c_add:
            st.subheader("Add Target")
            with st.container(border=True):
                with st.form("add_new", clear_on_submit=True):
                    name = st.text_input("Company Name")
                    url = st.text_input("Website URL")
                    if st.form_submit_button("Start Tracking", use_container_width=True):
                        if name and url:
                            self.db.save_snapshot(name, "Init scan...", url, "manual")
                            st.success(f"Added: {name}")
                            time.sleep(0.5)
                            st.rerun()

        with c_list:
            head_col, btn_col = st.columns([3, 1])
            with head_col:
                st.subheader("Database")
            with btn_col:
                if st.button("Reset All", type="primary", key="danger_reset"):
                    files = glob.glob(os.path.join(self.db.storage_folder, "*.json"))
                    for f in files: os.remove(f)
                    st.toast("System cleared", icon=None)
                    time.sleep(1)
                    st.rerun()

            files = glob.glob(os.path.join(self.db.storage_folder, "*.json"))
            if files:
                data_files = [{"name": os.path.basename(f).replace(".json", ""), "path": f} for f in files]
                df_files = pd.DataFrame(data_files)
                df_files["Delete"] = False

                edited = st.data_editor(
                    df_files[["name", "Delete"]],
                    column_config={
                        "name": "Active Target",
                        "Delete": st.column_config.CheckboxColumn("Remove", default=False)
                    },
                    hide_index=True, use_container_width=True
                )

                if st.button("Remove Selected"):
                    to_del = edited[edited["Delete"] == True]["name"].tolist()
                    for name in to_del:
                        path = next((x['path'] for x in data_files if x['name'] == name), None)
                        if path: os.remove(path)
                    st.rerun()
            else:
                st.info("No targets in database.")

    def run(self):
        if st.session_state.page == 'dashboard':
            self._render_dashboard()
        else:
            self._render_settings()


if __name__ == "__main__":
    try:
        import sys

        sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
        from data_manager import JsonDataManager

        manager = JsonDataManager()
    except:
        class MockManager:
            def __init__(self):
                self.storage_folder = "company_snapshots"
                if not os.path.exists(self.storage_folder): os.makedirs(self.storage_folder)

            def save_snapshot(self, n, c, u, t):
                import json
                with open(os.path.join(self.storage_folder, f"{n}.json"), 'w') as f:
                    json.dump([{"timestamp": datetime.now().isoformat(), "url": u, "tag": t, "content": c}], f)


        manager = MockManager()

    app = DashboardUI(manager)
    app.run()