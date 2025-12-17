import streamlit as st
import pandas as pd
import plotly.express as px
import os
import base64

# --- הגדרות עמוד (חייב להיות ראשון) ---
st.set_page_config(
    page_title="Crescendo Analyst",
    page_icon="🎹",
    layout="wide"
)


# ==============================================
# פונקציות עזר לטעינת תמונות ועיצוב
# ==============================================

def get_image_base64(path):
    """קורא קובץ תמונה וממיר אותו ל-base64 להטמעה ב-HTML"""
    try:
        with open(path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except FileNotFoundError:
        return None


# נתיב לקובץ הלוגו (מניח שהוא בתיקייה הראשית, רמה אחת מעל הקובץ הזה)
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
logo_path = os.path.join(project_root, 'logo.jpeg')
logo_b64 = get_image_base64(logo_path)

# ==============================================
# הזרקת CSS מותאם אישית (עיצוב צבעים)
# ==============================================
# פלטת צבעים:
# טקסט כחול כהה: #00008B
# רקע תכלת בהיר: #E0F7FA
# כפתורים/הדר תכלת כהה יותר: #80DEEA

st.markdown(f"""
    <style>
        /* 1. שינוי צבע הרקע הכללי של האפליקציה */
        .stApp {{
            background-color: #E0F7FA;
        }}

        /* 2. שינוי צבע הטקסט הכללי לכחול כהה */
        h1, h2, h3, h4, h5, h6, p, div, span, label, .stMarkdown {{
            color: #00008B !important;
        }}

        /* 3. עיצוב כפתורים */
        /* רקע תכלת כהה יותר, טקסט כחול כהה */
        .stButton > button {{
            background-color: #80DEEA !important;
            color: #00008B !important;
            border: none;
            font-weight: bold;
        }}
        /* צבע בעת ריחוף על כפתור */
        .stButton > button:hover {{
            background-color: #4DD0E1 !important;
        }}

        /* 4. תיקון ספציפי לטאבים שלא ייעלמו ברקע */
        .stTabs [data-baseweb="tab"] {{
            color: #00008B !important;
        }}
        .stTabs [aria-selected="true"] {{
            background-color: #80DEEA !important;
        }}

    </style>
""", unsafe_allow_html=True)

# ==============================================
# כותרת ראשית מעוצבת (HTML Injection)
# ==============================================
# יצירת פס כותרת עם רקע כהה יותר וקו תחתון, המשלב את הלוגו והטקסט

# הכנת תגית התמונה ב-HTML אם הקובץ נמצא
img_tag = f'<img src="data:image/jpeg;base64,{logo_b64}" style="height: 70px; margin-right: 20px; border-radius: 10px;">' if logo_b64 else ""

st.markdown(f"""
    <div style="
        background-color: #80DEEA; /* רקע תכלת כהה יותר */
        padding: 1.5rem;
        border-bottom: 5px solid #00008B; /* קו תחתון כחול כהה */
        margin-bottom: 30px; /* מרווח מהתוכן */
        display: flex;
        align-items: center;
        border-radius: 0 0 15px 15px;
    ">
        {img_tag}
        <div>
            <h1 style="margin: 0; padding: 0; font-size: 3em; text-shadow: 1px 1px 2px rgba(0,0,0,0.1);">Crescendo</h1>
            <p style="margin: 0; font-size: 1.2em; opacity: 0.8;">AI-Powered Strategic Pivot Detection</p>
        </div>
    </div>
""", unsafe_allow_html=True)

# ==============================================
# תוכן האפליקציה (ללא שינוי פונקציונלי)
# ==============================================

# יצירת טאבים לניווט
tab1, tab2, tab3 = st.tabs(["🚀 דשבורד ראשי", "📂 ארכיון נתונים", "⚙️ הגדרות"])

with tab1:
    st.header("סקירת מערכת")

    # מטריקות עליונות
    col1, col2, col3 = st.columns(3)
    col1.metric("חברות במעקב", "12", "+2 השבוע")
    col2.metric("התראות Pivot קריטיות", "3", "דורש בדיקה")
    col3.metric("סריקות היום", "45", "הושלמו בהצלחה")

    st.divider()

    # אזור הפעלה מהירה
    st.subheader("הרץ בדיקה חדשה")
    url_input = st.text_input("הכנס כתובת אתר (URL) לבדיקה מיידית:", placeholder="https://example.com")

    if st.button("🔍 הרץ סריקה וניתוח AI"):
        if url_input:
            st.info(f"מתחיל תהליך סריקה עבור: {url_input}...")
            # כאן יתחבר המנוע האמיתי שבנינו (main.py)
            st.progress(30)
        else:
            st.warning("אנא הזן כתובת URL תקינה.")

    st.divider()

    # גרף דמה (Plotly)
    st.subheader("מגמות שינוי (Demo Data)")
    # יצירת דאטה-פריים לדוגמה
    df = pd.DataFrame({
        "תאריך": pd.date_range(start="2023-01-01", periods=5),
        "ציון שינוי (OpenAI)": [10, 15, 80, 85, 90],
        "ציון שינוי (Monday)": [20, 22, 25, 30, 28]
    })
    # המרה לפורמט ארוך בשביל Plotly
    df_melted = df.melt('תאריך', var_name='חברה', value_name='ציון')

    # יצירת הגרף עם צבעים מותאמים
    fig = px.line(df_melted, x="תאריך", y="ציון", color='חברה', markers=True,
                  color_discrete_sequence=["#00008B", "#00BCD4"])  # שימוש בצבעים שלנו גם בגרף

    # עדכון רקע הגרף שיתאים לאפליקציה
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#00008B'
    )
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.header("ארכיון נתונים (JSON)")
    st.write("כאן יוצגו קבצי ה-JSON הגולמיים שנשמרו בתיקיית `company_snapshots`.")

    # הדמיה של מנהל קבצים
    st.selectbox("בחר חברה לצפייה בהיסטוריה:", ["OpenAI.json", "Monday.json", "Wix.json"])
    st.json({
        "id": 4,
        "timestamp": "2023-10-27T10:00:00",
        "tag": "daily",
        "url": "https://openai.com",
        "content": "...(טקסט גולמי ארוך)..."
    }, expanded=True)

with tab3:
    st.header("הגדרות מערכת")
    st.text_input("מפתח API (Google Gemini):", type="password", help="המפתח נשמר בקובץ .env")
    st.slider("רגישות זיהוי Pivot (סף ציון):", 0, 100, 75)
    st.button("שמור הגדרות")

# סרגל צד
with st.sidebar:
    st.subheader("אודות המערכת")
    st.info(
        """
        **Crescendo** היא מערכת לזיהוי שינויים אסטרטגיים (Pivots) 
        באתרי אינטרנט של חברות באמצעות AI.

        נבנה במסגרת האקתון.
        """
    )
    st.markdown("---")
    st.caption("© 2023 Crescendo Team")