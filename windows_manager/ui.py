import streamlit as st
import pandas as pd
import plotly.express as px
import os
import json
import glob
import time
from datetime import datetime


class DashboardUI:
    def __init__(self, data_manager):
        """
        מאתחל את הממשק. מקבל את ה-DataManager כדי לתקשר עם הקבצים.
        """
        self.db = data_manager

        # הגדרת עמוד בסיסית (חייבת להיות הפקודה הראשונה של סטרימליט)
        st.set_page_config(
            layout="wide",
            page_title="VC Scout - War Room",
            page_icon="🦅",
            initial_sidebar_state="expanded"
        )

    # --- לוגיקה ועיבוד נתונים ---

    def _get_real_data(self):
        """קורא את כל קבצי ה-JSON ומפרמט אותם לטבלה"""
        json_files = glob.glob(os.path.join(self.db.storage_folder, "*.json"))
        data = []

        for file_path in json_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    snapshots = json.load(f)

                if snapshots:
                    # לוקחים את העדכון האחרון
                    last_snap = snapshots[-1]
                    company_name = os.path.basename(file_path).replace(".json", "")

                    # חישוב זמן
                    snap_time = datetime.fromisoformat(last_snap['timestamp'])

                    # יצירת שורה לטבלה
                    # הערה: כשנחבר את ה-AI, הוא ימלא את השדות 'severity' ו-'summary' בצורה מדויקת יותר
                    content = last_snap.get('content', '')
                    data.append({
                        "company": company_name,
                        "timestamp": snap_time,
                        "url": last_snap.get('url', '#'),
                        "type": last_snap.get('tag', 'General'),
                        "content_preview": content[:100] + "...",
                        "full_content": content,  # נשמר לצורך החלון הקופץ
                        "severity": "High" if "Pivot" in content or "Bankruptcy" in content else "Low"
                    })
            except Exception as e:
                print(f"Error reading file {file_path}: {e}")

        # מיון לפי הזמן החדש ביותר
        df = pd.DataFrame(data)
        if not df.empty:
            df = df.sort_values(by="timestamp", ascending=False)
        return df

    # --- רכיבי תצוגה (Components) ---

    @st.dialog("ניתוח עומק - פרטי אירוע 🔍")
    def _show_popup_details(self, row_data):
        """חלון קופץ (Popup) שמציג את הפרטים של חברה ספציפית"""
        st.caption(f"זמן זיהוי: {row_data['timestamp']}")

        col1, col2 = st.columns([1, 3])
        with col1:
            st.metric("רמת דחיפות", row_data['severity'])
            st.markdown(f"**סוג שינוי:** {row_data['type']}")
            st.link_button("מעבר לאתר החברה 🌐", row_data['url'])

        with col2:
            st.subheader("תקציר השינוי")
            st.info(row_data['content_preview'])

            with st.expander("הצג טקסט מלא שנשמר"):
                st.code(row_data['full_content'], language='text')

    def _render_sidebar(self):
        st.sidebar.title("🦅 VC Scout")
        st.sidebar.markdown("---")
        return st.sidebar.radio("מרכז שליטה:", ["Live Dashboard", "ניהול פורטפוליו"])

    def _render_dashboard(self):
        """המסך הראשי - ציר זמן וטבלה"""

        # כותרת עם מתג "Live"
        c1, c2 = st.columns([4, 1])
        c1.title("חדר מצב - מודיעין עסקי")

        with c2:
            # מנגנון רענון אוטומטי
            is_live = st.toggle("🔴 Live Mode", value=False)
            if is_live:
                time.sleep(5)  # רענון כל 5 שניות
                st.rerun()

        # טעינת נתונים
        df = self._get_real_data()

        if df.empty:
            st.warning("אין נתונים להצגה. הוסף חברות בטאב הניהול.")
            return

        # 1. מטריקות KPI
        kpi1, kpi2, kpi3 = st.columns(3)
        kpi1.metric("חברות במעקב", len(df))
        # ספירת עדכונים מהיום
        today_updates = len(df[df['timestamp'] > datetime.now().replace(hour=0, minute=0, second=0)])
        kpi2.metric("עדכונים מהיממה האחרונה", today_updates)
        kpi3.metric("התראות קריטיות", len(df[df['severity'] == 'High']))

        st.markdown("---")

        # 2. ציר זמן ויזואלי
        st.subheader("📅 ציר זמן פעילות")
        fig = px.scatter(
            df, x="timestamp", y="company",
            color="severity", size_max=15,
            color_discrete_map={"High": "red", "Low": "blue"},
            hover_data=["type"],
            height=300
        )
        st.plotly_chart(fig, use_container_width=True)

        # 3. טבלה אינטראקטיבית
        st.subheader("🚨 פיד התראות (לחץ על שורה לפירוט)")

        event = st.dataframe(
            df,
            on_select="rerun",  # מאפשר לחיצה על שורה
            selection_mode="single-row",
            use_container_width=True,
            column_config={
                "company": "שם החברה",
                "timestamp": st.column_config.DatetimeColumn("זמן זיהוי", format="HH:mm DD/MM"),
                "type": "סוג אירוע",
                "severity": st.column_config.TextColumn("דחיפות"),
                "content_preview": st.column_config.TextColumn("תקציר", width="large"),
                "url": st.column_config.LinkColumn("לינק"),
                "full_content": None  # מוסתר
            },
            hide_index=True
        )

        # לוגיקה לפתיחת החלון הקופץ אם נבחרה שורה
        if len(event.selection.rows) > 0:
            selected_index = event.selection.rows[0]
            selected_row_data = df.iloc[selected_index]
            self._show_popup_details(selected_row_data)

    def _render_settings(self):
        """מסך הגדרות והוספה - מתוקן למניעת קריסה"""
        st.title("⚙️ ניהול ומעקב")

        with st.container(border=True):
            st.subheader("הוספת חברה חדשה")

            # --- התיקון הגדול: clear_on_submit=True ---
            # זה גורם לטופס להתנקות לבד אוטומטית לאחר הלחיצה, בלי שנצטרך לגעת ב-Session State
            with st.form("new_company_form", clear_on_submit=True):
                c1, c2 = st.columns(2)

                name = c1.text_input("שם חברה (באנגלית)")
                url = c2.text_input("כתובת אתר (URL)")

                submitted = st.form_submit_button("הוסף למעקב ➕", use_container_width=True)

                if submitted:
                    if name and url:
                        # 1. שמירה בפועל
                        self.db.save_snapshot(name, "Initial scan pending...", url, "manual_init")

                        # 2. הודעת הצלחה
                        st.success(f"החברה {name} נוספה בהצלחה!")

                        # --- מחקנו את השורות שגרמו לקריסה! ---
                        # (st.session_state.input_name = "" -> כבר לא צריך את זה)

                        # 3. המתנה קצרה כדי שהמשתמש יראה את ה-Success לפני שהמסך מתרענן
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("חובה למלא שם וכתובת")

        st.subheader("קבצים במערכת")
        if os.path.exists(self.db.storage_folder):
            files = os.listdir(self.db.storage_folder)
            if files:
                st.table(pd.DataFrame(files, columns=["שם קובץ JSON"]))
            else:
                st.info("התיקייה ריקה.")


    def run(self):
        """פונקציית ההרצה הראשית"""
        page = self._render_sidebar()

        if page == "Live Dashboard":
            self._render_dashboard()
        else:
            self._render_settings()


# --- הבלוק שמאפשר הרצה עצמאית לבדיקה (Test Mode) ---
if __name__ == "__main__":
    try:
        import sys

        # הוספת התיקייה שמעל ל-Path כדי למצוא את המודולים של הפרויקט
        sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
        from data_manager import JsonDataManager

        # יצירת המנהל האמיתי
        manager = JsonDataManager()

    except Exception as e:
        print(f"⚠️ Running in TEST mode (Mock Data) because: {e}")


        # מחלקת דמה למקרה שהייבוא נכשל (כדי שהחלון יעבוד בכל זאת)
        class MockManager:
            def __init__(self):
                self.storage_folder = "company_snapshots"
                if not os.path.exists(self.storage_folder):
                    os.makedirs(self.storage_folder)

            def save_snapshot(self, company_name, content, url, tag):
                # יצירת קובץ דמה לבדיקה
                import json
                file_path = os.path.join(self.storage_folder, f"{company_name}.json")
                # קורא קודם אם יש משהו
                current_data = []
                if os.path.exists(file_path):
                    try:
                        with open(file_path, 'r') as f:
                            current_data = json.load(f)
                    except:
                        pass

                # מוסיף חדש
                current_data.append({
                    "timestamp": datetime.now().isoformat(),
                    "url": url,
                    "tag": tag,
                    "content": content
                })

                with open(file_path, 'w') as f:
                    json.dump(current_data, f)


        manager = MockManager()

    # יצירה והרצה של ה-UI
    app = DashboardUI(manager)
    app.run()