# main.py

import os
import re
import asyncio
import json
from datetime import datetime
from dataclasses import asdict
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# --- אימפורטים לתשתיות נתונים ---
from ScraperEngine.database_api import MongoDatabaseClient
from data_manager.JsonDataManager import JsonDataManager

# --- אימפורט השירותים ---
from ScraperEngine.ScraperService import ScraperService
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

# 2. אתחול הצייד (Scraper)
scraper_service = ScraperService(data_manager=local_db)

# 3. אתחול האנליסט (Analyst)
# משתמש במפתח ORI4_API_KEY כפי שמופיע בקוד שלך
gemini_key = os.getenv("SHMUEL2_KEY")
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


class DeepCompareRequest(BaseModel):
    company_name: str
    url: str
    target_date: str  # Format: YYYY-MM-DD


# ==========================================
#          Helper Functions
# ==========================================

def build_archive_url(original_url: str, target_date_str: str) -> str:
    """
    בונה לינק לארכיון בצורה פשוטה על ידי שרשור מחרוזות.
    שימוש ב-id_ מבטיח קבלת HTML נקי ללא ה-Toolbar של Wayback.
    """
    try:
        dt = datetime.strptime(target_date_str, "%Y-%m-%d")
        timestamp = dt.strftime("%Y%m%d000000")
    except:
        # ברירת מחדל למקרה של תאריך לא תקין
        timestamp = "20240101000000"

    archive_url = f"https://web.archive.org/web/{timestamp}id_/{original_url}"
    print(f"🔨 Constructed Archive URL: {archive_url}")
    return archive_url


def extract_date(url: str):
    """
    מחלץ את התאריך המדויק מכתובת הארכיון (Wayback Timestamp).
    אם מדובר בלינק רגיל, מחזיר את הזמן הנוכחי בפורמט ISO.
    """
    pattern = r"/web/(\d{14})"
    match = re.search(pattern, url)
    if match:
        timestamp = match.group(1)
        try:
            dt = datetime.strptime(timestamp, "%Y%m%d%H%M%S")
            return dt.isoformat()
        except ValueError:
            pass
    return datetime.now().isoformat()


# ==========================================
#          Endpoints
# ==========================================

# --- Endpoint 1: הצייד הבודד (סריקה רגילה) ---
@app.post("/analyze")
async def analyze_company(request: AnalysisRequest):
    try:
        result = scraper_service.execute_research(request.url, request.company_name)

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        # חילוץ תאריך מהכתובת הסופית שהצייד הגיע אליה עבור דיוק מרבי
        effective_url = result.get('url', request.url)

        snapshot = {
            "name": request.company_name,
            "url": effective_url,
            "content": result,
            "created_at": extract_date(effective_url),
            "type": "standard_scan"
        }

        cloud_db.collection.insert_one(snapshot)
        snapshot["_id"] = str(snapshot["_id"])

        return {"status": "success", "data": snapshot}
    except Exception as e:
        print(f"Error in analyze: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# --- Endpoint 2: האנליסט (השוואה ידנית מהיסטוריה) ---
@app.post("/compare")
async def compare_analyses(request: CompareRequest):
    try:
        print(f"🔄 Running Analyst Comparison...")
        comparison_result = analyst_engine.analyze(
            old_text=request.old_text,
            new_text=request.new_text,
            context_label=request.context
        )
        return {"status": "success", "data": asdict(comparison_result)}
    except Exception as e:
        print(f"❌ Analyst Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# --- Endpoint 3: מכונת הזמן (סריקה מקבילית כפולה) ---
@app.post("/analyze-compare")
async def analyze_and_compare(request: DeepCompareRequest):
    try:
        print(f"🚀 Starting Parallel Deep Comparison for {request.company_name}...")

        # 1. הכנת כתובות ה-URL
        live_url = request.url
        requested_archive_url = build_archive_url(request.url, request.target_date)

        # 2. יצירת משימות להרצה מקבילית (Threads)
        # שניהם משתמשים ב-mode="selenium" כי הכתובות מוכנות
        task_live = asyncio.to_thread(
            scraper_service.execute_research,
            url=live_url,
            company_name=request.company_name,
            mode="selenium",
            days_ago=0
        )

        task_archive = asyncio.to_thread(
            scraper_service.execute_research,
            url=requested_archive_url,
            company_name=request.company_name,
            mode="selenium",
            days_ago=0
        )

        # 3. הרצה בו-זמנית של שני הדפדפנים
        print("⏳ Running browsers in parallel...")
        result_live, result_archive = await asyncio.gather(task_live, task_archive)

        # 4. חילוץ כתובות אפקטיביות לאחר Redirects
        effective_archive_url = result_archive.get('url', requested_archive_url)
        effective_live_url = result_live.get('url', live_url)

        # 5. שמירה לדאטה בייס עם תאריכים מדויקים המבוססים על תוצאות הסריקה בפועל

        # שמירת סריקת ה-Live
        cloud_db.collection.insert_one({
            "name": request.company_name,
            "url": effective_live_url,
            "content": result_live,
            "created_at": extract_date(effective_live_url),
            "type": "live_scan_parallel"
        })

        # שמירת סריקת הארכיון עם התאריך האמיתי שחולץ מהארכיון
        cloud_db.collection.insert_one({
            "name": request.company_name,
            "url": effective_archive_url,
            "content": result_archive,
            "created_at": extract_date(effective_archive_url),
            "type": "archive_scan_parallel"
        })

        # 6. השוואת AI בין התוצאות
        print("⚖️ AI Analyst comparing results...")
        comparison_result = analyst_engine.analyze(
            old_text=json.dumps(result_archive, ensure_ascii=False),
            new_text=json.dumps(result_live, ensure_ascii=False),
            context_label=f"Time Travel Analysis: {request.target_date} vs Today"
        )

        return {
            "status": "success",
            "live_data": result_live,
            "archive_data": result_archive,
            "comparison": asdict(comparison_result)
        }

    except Exception as e:
        print(f"❌ Parallel Process Error: {e}")
        import traceback
        traceback.print_exc()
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


@app.delete("/companies/{snapshot_id}")
async def delete_company_record(snapshot_id: str):
    try:
        snapshot = cloud_db.get_snapshot(snapshot_id)
        if not snapshot:
            raise HTTPException(status_code=404, detail="Snapshot not found")

        company_name = snapshot.get("name")
        success = cloud_db.delete_snapshot(snapshot_id)

        if not success:
            raise HTTPException(status_code=500, detail="Failed to delete from Cloud DB")

        if company_name:
            local_db.delete_company_files(company_name)

        return {"status": "success", "id": snapshot_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8002)