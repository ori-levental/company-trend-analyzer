import os
from dotenv import load_dotenv
from ai_analysis.factory import AnalyzerFactory

# טעינת משתני סביבה (המפתח של ג'מיני)
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# --- הדמיית נתונים (Mock Data) ---
# נניח שיש לנו סטארטאפ בשם "ChefAI"

# טקסט 1: לפני שנה (החברה התחילה בתור אפליקציה למתכונים)
text_1_year_ago = """
ChefAI is the ultimate cooking companion for home cooks.
Our AI suggests recipes based on ingredients you have in your fridge.
Join our B2C community and start cooking smarter today.
Pricing: $9.99/month for premium recipes.
"""

# טקסט 2: אתמול (עדיין אפליקציה, נוסף פיצ'ר קטן)
text_yesterday = """
ChefAI is the ultimate cooking companion for home cooks.
Our AI suggests recipes based on ingredients you have in your fridge.
NEW: Integration with Walmart for grocery delivery!
Pricing: $9.99/month for premium recipes.
"""

# טקסט 3: היום (פיבוט ענק! עברו למכור למסעדות)
text_today = """
ChefAI is now SupplyChainAI.
We provide enterprise-grade predictive inventory management for Restaurant Chains.
Reduce food waste by 30% using our logistics engine.
Contact sales for Enterprise API access.
"""

def print_report(title: str, result):
    """פונקציית עזר להדפסה יפה של התוצאות"""
    print(f"\n{'='*20} {title} {'='*20}")
    print(f"📊 ציון שינוי: {result.score}/100")
    print(f"🏷️ קטגוריה: {result.category}")
    print(f"💡 שורה תחתונה: {result.bottom_line}")  # השדה החדש שהוספנו!
    print(f"📝 סיכום מנהלים: {result.executive_summary}")
    print(f"🔍 הוכחות: {result.evidence}")
    print("="*60)

# --- הרצת הבדיקה ---
if __name__ == "__main__":
    if not api_key:
        print("❌ שגיאה: חסר מפתח API בקובץ .env")
        exit()

    print("🚀 מתחיל ניתוח מערכת...\n")

    # 1. יצירת האנליסט (מסוג Gemini)
    analyzer = AnalyzerFactory.create_analyzer("gemini", api_key)

    # --- תרחיש א': בדיקה יומית רגילה ---
    # משווים את "אתמול" מול "היום" (השינוי הגדול קרה הלילה)
    print("--- בודק שינוי יומי (Daily Check) ---")
    result_daily = analyzer.analyze(
        old_text=text_yesterday,
        new_text=text_today,
        context_label="Daily Monitoring - Immediate alerts"
    )
    print_report("דוח יומי", result_daily)

    # --- תרחיש ב': בדיקה שנתית אסטרטגית ---
    # משווים את "לפני שנה" מול "היום"
    # כאן אנחנו מצפים שה-AI ידגיש את השינוי העסקי העצום
    print("\n--- בודק שינוי שנתי (Strategic Review) ---")
    result_yearly = analyzer.analyze(
        old_text=text_1_year_ago,
        new_text=text_today,
        context_label="Yearly Strategic Review - Focus on Pivot"
    )
    print_report("דוח שנתי אסטרטגי", result_yearly)