import os
from datetime import datetime
from dataclasses import asdict
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# --- רכיבי הצייד (Scraper Engine) ---
from ScraperEngine.ScraperAPI import ScraperAPI
from ScraperEngine.ai_agent import AIAgent
from ScraperEngine.deep_researcher import DeepResearcher
from ScraperEngine.database_api import MongoDatabaseClient
from data_manager.JsonDataManager import JsonDataManager

# --- רכיבי האנליסט (Analyst Project) ---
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

# 1. אתחול הצייד (למטרות סריקה בלבד)
scraper = ScraperAPI()
ai_agent = AIAgent()  # ה-Agent הפנימי של הצייד לסיכום המידע
local_db = JsonDataManager()
cloud_db = MongoDatabaseClient()
researcher = DeepResearcher(scraper, ai_agent, local_db)

# 2. אתחול האנליסט (למטרות השוואה בלבד)
# אנו יוצרים אותו פעם אחת בעליית השרת
gemini_key = os.getenv("SHMUEL_API_KEY")
analyst_engine = AnalyzerFactory.create_analyzer("gemini", gemini_key or "")


class AnalysisRequest(BaseModel):
    company_name: str
    url: str


class CompareRequest(BaseModel):
    old_text: str
    new_text: str
    context: str


# --- Endpoint 1: הצייד (הבאת מידע) ---
@app.post("/analyze")
async def analyze_company(request: AnalysisRequest):
    """
    מפעיל את ה-ScraperEngine כדי לסרוק, לסנן ולנתח דף בודד.
    """
    try:
        # הפעלת הצייד
        result = researcher.run_research(request.url, request.company_name)

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        # שמירה ב-DB
        snapshot = {
            "name": request.company_name,
            "url": request.url,
            "content": result,
            "created_at": datetime.now().isoformat()
        }

        cloud_db.collection.insert_one(snapshot)
        snapshot["_id"] = str(snapshot["_id"])  # מניעת קריסה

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


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001)