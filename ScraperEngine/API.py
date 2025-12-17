import uvicorn
import os
import json
from datetime import datetime

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from supabase import create_client, Client

# --- ייבוא המודולים שלך (ודא שהנתיבים נכונים) ---
try:
    from ScraperEngine.ScraperAPI import ScraperAPI
    from ScraperEngine.ai_agent import AIAgent
    from ScraperEngine.deep_researcher import DeepResearcher
    from data_manager.JsonDataManager import JsonDataManager
except ImportError:
    print("⚠️ שגיאת ייבוא: ודא שתיקיות ScraperEngine ו-data_manager קיימות.")

# ==========================================
# 1. הגדרות והגדרת Supabase Manager
# ==========================================

load_dotenv()

# הגדר כאן את המפתחות שלך (או עדיף - משוך ממשתני סביבה)
SUPABASE_URL = os.getenv("SUPERBASE_URL")
SUPABASE_KEY = os.getenv("SUPERBASE_KEY")  # עדיף Service Role לכתיבה, או Anon אם ה-RLS מאפשר
TABLE_NAME = "companies"  # שם הטבלה שיצרת ב-Supabase


class SupabaseManager:
    def __init__(self, url: str, key: str):
        if not url or "YOUR_" in url:
            print("⚠️ Supabase URL is missing or default.")
            self.supabase = None
            return

        try:
            self.supabase: Client = create_client(url, key)
            print("✅ Connected to Supabase Client")
        except Exception as e:
            print(f"❌ Failed to init Supabase: {e}")
            self.supabase = None

    def upload_company_json(self, table_name: str, company_name: str, company_url: str, json_data: dict):
        """
        מעלה או מעדכן את נתוני החברה ב-Supabase
        """
        if not self.supabase:
            print("❌ Supabase client is not initialized.")
            return None

        try:
            payload = {
                "name": company_name,
                "url": company_url,
                "content": json_data,  # מוודא שהעמודה ב-DB היא מסוג JSONB
                "updated_at": datetime.now().isoformat()
            }

            # שימוש ב-upsert לפי עמודת 'name'
            response = self.supabase.table(table_name).upsert(payload, on_conflict='name').execute()

            print(f"✅ [Supabase] Data saved for: {company_name}")
            return response

        except Exception as e:
            print(f"❌ [Supabase Error]: {e}")
            return None


# ==========================================
# 2. הגדרת ה-API
# ==========================================

app = FastAPI(title="Deep Research API + Supabase", version="3.0")

# משתנים גלובליים לניהול ה-State
researcher_instance = None
supabase_manager = None


class AnalyzeRequest(BaseModel):
    url: str
    company_name: str


@app.on_event("startup")
def startup_event():
    """
    אתחול המערכת בעליית השרת
    """
    global researcher_instance, supabase_manager

    print("🚀 System Startup...")

    # 1. אתחול Supabase
    supabase_manager = SupabaseManager(SUPABASE_URL, SUPABASE_KEY)

    # 2. אתחול מנועי המחקר
    try:
        scraper = ScraperAPI()
        ai_agent = AIAgent()
        data_manager = JsonDataManager()  # עדיין משתמשים בזה לשמירה מקומית כגיבוי, אם רוצים

        researcher_instance = DeepResearcher(scraper, ai_agent, data_manager)
        print("🤖 DeepResearcher is Ready!")
    except Exception as e:
        print(f"❌ Critical Error initializing researcher: {e}")


@app.post("/api/v1/analyze")
def run_analysis(request: AnalyzeRequest):
    """
    מקבל לינק -> מפעיל חוקר -> מעלה ל-Supabase
    """
    if not researcher_instance:
        raise HTTPException(status_code=500, detail="Researcher logic not initialized")

    print(f"\n🔔 Starting analysis for: {request.company_name}...")

    try:
        # 1. הרצת המחקר (פעולה כבדה)
        final_result = researcher_instance.run_research(
            target_url=request.url,
            company_name=request.company_name
        )

        # 2. בדיקת שגיאות
        if "error" in final_result:
            print(f"❌ Research Failed: {final_result['error']}")
            raise HTTPException(status_code=400, detail=final_result['error'])

        # 3. העלאה ל-Supabase
        if supabase_manager:
            supabase_manager.upload_company_json(
                table_name=TABLE_NAME,
                company_name=request.company_name,
                company_url=request.url,
                json_data=final_result
            )
        else:
            print("⚠️ Skipping Supabase upload (Manager not active)")

        # 4. החזרת תשובה ללקוח
        return {
            "status": "success",
            "company": request.company_name,
            "data": final_result
        }

    except HTTPException as he:
        raise he
    except Exception as e:
        print(f"❌ Server Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    # הרצת השרת
    uvicorn.run(app, host="0.0.0.0", port=8000)