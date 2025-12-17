import os
import json
import time
from dotenv import load_dotenv, find_dotenv
# נניח ש-ScraperAPI היא ספרייה קיימת שמאפשרת גישה ל-Wayback/Live Scraping
from ScraperEngine.ScraperAPI import ScraperAPI
import google.generativeai as genai

load_dotenv(find_dotenv())

# --- הגדרות ---
# הגדרה נמוכה לצורך דוגמה, בפועל נרצה מספר גבוה יותר
DEEP_DIVE_LIMIT = 2
# מילות מפתח המגדירות את האסטרטגיה של GitHub
INTERESTING_KEYWORDS = ["copilot", "ai", "actions", "codespaces", "security", "enterprise"]


# ---------------------------------------------------------

# ---------------------------------------------------------
# פונקציה 1: איסוף נתונים (ראשי + צלילה) - גנרית וזהה לניבדיה
# ---------------------------------------------------------
def get_consolidated_data(scraper, base_url, mode, days_ago, era_name):
    """
    מבצעת סריקה לדף הראשי ואז 'צוללת לעומק' (Deep Dive) ללינקים אסטרטגיים
    שמכילים את מילות המפתח המוגדרות.
    """
    print(f"\n--- Processing {era_name} Era ({mode}) ---")

    # 1. סריקת דף הבית
    print(f"🏠 Scraping Homepage: {base_url}")
    root_result = scraper.scrape_url(base_url, mode=mode, days_ago=days_ago)

    if not root_result.success:
        print(f"❌ Failed to scrape homepage for {era_name}")
        return ""

    # שמירת החלק הראשון של הטקסט הנקי של דף הבית
    combined_text = f"=== HOMEPAGE ({era_name}) ===\n{root_result.clean_text[:15000]}\n\n"

    # 2. בחירת לינקים לצלילה (Deep Dive Targets)
    targets = []

    # הלולאה שסורקת את כל הלינקים שמופיעים בדף הראשי
    for link in root_result.links:
        href = ""
        text = ""

        if isinstance(link, dict):
            href = link.get('href', '')
            text = link.get('text', '')
        elif isinstance(link, str):
            href = link
            text = link

        # סינון חכם: מחפש מילות מפתח אסטרטגיות בלינקים ובטקסט שלהם
        if href and any(kw in href.lower() or (text and kw in text.lower()) for kw in INTERESTING_KEYWORDS):
            # מניעת כפילויות ולינקים חיצוניים
            if href not in targets and href != base_url and "facebook" not in href and "twitter" not in href:
                targets.append(href)

    # הגבלה לכמות הלינקים המוגדרת
    targets = targets[:DEEP_DIVE_LIMIT]
    print(f"🔎 Identified {len(targets)} strategic links for deep dive: {targets}")

    # 3. צלילה לעומק
    for i, deep_url in enumerate(targets):
        print(f"   🤿 [{i + 1}/{len(targets)}] Deep diving: {deep_url}...")

        # סריקה רקורסיבית (רקורסיה שטוחה) של הדפים הפנימיים
        sub_result = scraper.scrape_url(deep_url, mode=mode, days_ago=days_ago)

        if sub_result.success:
            print(f"      ✅ Extracted {len(sub_result.clean_text)} chars.")
            combined_text += f"=== INTERNAL PAGE: {deep_url} ===\n{sub_result.clean_text[:10000]}\n\n"
        else:
            print(f"      ❌ Failed to dive.")

    return combined_text


# ---------------------------------------------------------
# פונקציה 2: ניתוח AI (משתמשת ב-Gemini להשוואה אסטרטגית)
# ---------------------------------------------------------
def analyze_deep_pivot(api_key, past_text, present_text):
    """
    שולחת את הנתונים המאוחדים של העבר וההווה למודל AI לצורך ניתוח אסטרטגי.
    """
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-flash-latest")

    # הפרומפט מותאם לניתוח של GitHub: מעבר מ-Code Hosting ל-AI Platform.
    prompt = f"""
    You are a Strategic Analyst analyzing GitHub.
    I have performed a DEEP CRAWL on their website (Homepage + Internal Strategy Pages).

    Compare the Strategy from 6 Months Ago vs Today.

    --- PAST DATA (Archive - 6 Months Ago) ---
    {past_text[:40000]}

    --- PRESENT DATA (Live - Today) ---
    {present_text[:40000]}

    TASK:
    1. Analyze the balance between "Code Hosting/Collaboration" vs "AI-Native Development" (Copilot/Codespaces).
    2. Did the focus on Security, Enterprise, or CI/CD (GitHub Actions) increase?
    3. Look for evidence supporting GitHub's transition from a tool to a full platform.

    OUTPUT JSON ONLY:
    {{ 
        "score": 0, 
        "category": "String", 
        "summary": "String", 
        "evidence": [
            {{ "area": "Subject", "past": "Quote/Observation", "current": "Quote/Observation", "insight": "..." }}
        ] 
    }}
    """
    try:
        response = model.generate_content(prompt)
        # ניקוי הפלט להבטחת תקינות JSON
        clean_json = response.text.replace("```json", "").replace("```", "").strip()
        return json.loads(clean_json)
    except Exception as e:
        print(f"AI Error: {e}")
        return None


# ---------------------------------------------------------
# Main Execution
# ---------------------------------------------------------
def main():
    # ודא שמפתח ה-API של גוגל מוגדר בקובץ .env
    api_key = os.getenv("ARIEL_API_KEY")
    scraper = ScraperAPI()
    target_url = "https://github.com/"  # דף הבית של GitHub

    # פרק זמן לבדיקה: 180 יום (6 חודשים)
    DAYS_BACK = 180

    print("🚀 Starting GITHUB DEEP DIVE Analysis (6 Months Pivot)...")

    # 1. שליחת סורק לעבר (Wayback Machine)
    past_data = get_consolidated_data(scraper, target_url, "wayback", DAYS_BACK, "PAST")

    # 2. שליחת סורק להווה (Live Scraping)
    present_data = get_consolidated_data(scraper, target_url, "selenium", 0, "PRESENT")

    # 3. ניתוח AI
    if past_data and present_data:
        print("\n🧠 AI is analyzing the MASSIVE dataset for GitHub's strategic pivot...")
        analysis = analyze_deep_pivot(api_key, past_data, present_data)

        # 4. הדפסת תוצאות
        if analysis:
            print("\n" + "=" * 60)
            print(f"💎 DEEP DIVE RESULT: GITHUB")
            print("=" * 60)
            print(f"SCORE:    {analysis.get('score')}/100")
            print(f"CATEGORY: {analysis.get('category')}")
            print(f"SUMMARY:  {analysis.get('summary')}")
            print("-" * 60)
            for ev in analysis.get('evidence', []):
                print(f"• {ev['area'].upper()}")
                print(f"  Old: {ev['past'][:100]}...")
                print(f"  New: {ev['current'][:100]}...")
                print(f"  Insight: {ev['insight']}")
                print()


if __name__ == "__main__":
    main()