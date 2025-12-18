# main.py

import os
import re
from datetime import datetime
import asyncio
from dataclasses import asdict
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# --- אימפורטים לתשתיות נתונים ---
from ScraperEngine.database_api import MongoDatabaseClient
from data_manager.JsonDataManager import JsonDataManager

# --- אימפורט השירות החדש שיצרנו ---
from ScraperEngine.ScraperService import ScraperService

# --- אימפורט האנליסט ---
from ScraperEngine.factory import AnalyzerFactory

load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
#          Setup & Initialization
# ==========================================

# 1. ניהול מידע (DBs)
local_db = JsonDataManager()
cloud_db = MongoDatabaseClient()

# 2. אתחול הצייד (Scraper) דרך השירות החדש
scraper_service = ScraperService(data_manager=local_db)

# 3. אתחול האנליסט (Analyst)
gemini_key = os.getenv("SHMUEL_API_KEY")
analyst_engine = AnalyzerFactory.create_analyzer("gemini", gemini_key or "")


# ==========================================
#          Models
# ==========================================

class AnalysisRequest(BaseModel):
    company_name: str
    url: str


class CompareRequest(BaseModel):
    old_text: str
    new_text: str
    context: str


# ==========================================
#          Endpoints
# ==========================================

def extract_date(url: str):
    # שיניתי את ה-Regex כך שלא יחייב לוכסן בסוף
    # הוא מחפש /web/ ואז 14 ספרות. זה תופס גם כתובות רגילות וגם id_
    pattern = r"/web/(\d{14})"

    match = re.search(pattern, url)
    if match:
        print("hello world")
        timestamp = match.group(1)
        try:
            dt = datetime.strptime(timestamp, "%Y%m%d%H%M%S")
            return dt.isoformat()
        except ValueError:
            pass  # למקרה שהספרות אינן תאריך תקין

    return datetime.now().isoformat()


@app.post("/analyze-parallel")
async def analyze_multiple_companies(requests: list[AnalysisRequest]):
    """
    מקבל רשימה של חברות (למשל: גרסה ישנה וחדשה) ומריץ סריקה במקביל.
    """
    if not requests:
        raise HTTPException(status_code=400, detail="No requests provided")

    # יצירת משימות להרצה מקבילית
    tasks = [run_single_analysis(req) for req in requests]

    # הפעלה של כל הסריקות בו-זמנית והמתנה לסיומן
    results = await asyncio.gather(*tasks)

    return {"status": "success", "results": results}

# --- Endpoint 1: הצייד (הבאת מידע) ---
@app.post("/analyze")
async def analyze_company(request: AnalysisRequest):
    """
    מפעיל את ה-ScraperService כדי לסרוק ולנתח, ושומר את התוצאה ב-DB הענן.
    """
    try:
        # שימוש בשירות החדש במקום ב-researcher ישירות
        result = scraper_service.execute_research(request.url, request.company_name)

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        # שמירה ב-DB
        snapshot = {
            "name": request.company_name,
            "url": request.url,
            "content": result,
            "created_at": extract_date(request.url)
        }

        cloud_db.collection.insert_one(snapshot)
        snapshot["_id"] = str(snapshot["_id"])

        return {"status": "success", "data": snapshot}
    except Exception as e:
        print(f"Error in analyze: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# --- Endpoint 2: האנליסט (השוואה) ---
@app.post("/compare")
async def compare_analyses(request: CompareRequest):
    """
    מפעיל את פרוייקט ה-Analyst כדי להשוות בין שני טקסטים שכבר קיימים.
    """
    try:
        print(f"🔄 Running Analyst Comparison...")

        # שימוש באנליסט החיצוני ללוגיקה של ההשוואה
        comparison_result = analyst_engine.analyze(
            old_text=request.old_text,
            new_text=request.new_text,
            context_label=request.context
        )

        # המרה ל-JSON (כי זה dataclass)
        return {"status": "success", "data": asdict(comparison_result)}

    except Exception as e:
        print(f"❌ Analyst Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# --- Endpoints לניהול מידע ---
@app.get("/companies")
async def get_all_companies():
    try:
        cursor = cloud_db.collection.find().sort("created_at", -1)
        companies = list(cursor)
        for c in companies:
            c["_id"] = str(c["_id"])
        return {"status": "success", "data": companies}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/companies/{name}")
async def get_company_history(name: str):
    try:
        cursor = cloud_db.collection.find({"name": name}).sort("created_at", -1)
        history = list(cursor)
        for h in history:
            h["_id"] = str(h["_id"])
        return {"status": "success", "data": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# --- תוספת עבור מחיקה ---
@app.delete("/companies/{snapshot_id}")
async def delete_company_record(snapshot_id: str):
    """
    מחיקת רשומה: מוחק מ-MongoDB וגם מנקה את הקבצים המקומיים.
    """
    try:
        # 1. משיכת המידע לפני המחיקה כדי לקבל את שם החברה
        snapshot = cloud_db.get_snapshot(snapshot_id)
        if not snapshot:
            raise HTTPException(status_code=404, detail="Snapshot not found")

        company_name = snapshot.get("name")

        # 2. מחיקה מהענן
        success = cloud_db.delete_snapshot(snapshot_id)
        if not success:
            raise HTTPException(status_code=500, detail="Failed to delete from Cloud DB")

        # 3. מחיקה מקומית (אופציונלי - לא מכשיל את הבקשה אם נכשל)
        deleted_files = 0
        if company_name:
            deleted_files = local_db.delete_company_files(company_name)

        return {
            "status": "success",
            "message": f"Deleted from cloud and {deleted_files} local files",
            "id": snapshot_id
        }

    except Exception as e:
        print(f"Delete Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    # שים לב ששינינו את זה להריץ את ה-app הנוכחי
    uvicorn.run(app, host="0.0.0.0", port=8000)