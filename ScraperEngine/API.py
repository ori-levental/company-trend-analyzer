import os
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from ScraperEngine.ScraperAPI import ScraperAPI
from ScraperEngine.ai_agent import AIAgent
from ScraperEngine.deep_researcher import DeepResearcher
from ScraperEngine.database_api import MongoDatabaseClient
from data_manager.JsonDataManager import JsonDataManager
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

# אתחול רכיבים
scraper = ScraperAPI()
ai_agent = AIAgent()
local_db = JsonDataManager()
cloud_db = MongoDatabaseClient()
researcher = DeepResearcher(scraper, ai_agent, local_db)

# אתחול המנתח להשוואות
comparison_analyzer = AnalyzerFactory.create_analyzer("gemini", os.getenv("GEMINI_API_KEY", ""))


class AnalysisRequest(BaseModel):
    company_name: str
    url: str


class CompareRequest(BaseModel):
    old_text: str
    new_text: str
    context: str


@app.post("/analyze")
async def analyze_company(request: AnalysisRequest):
    try:
        # הרצת המחקר
        result = researcher.run_research(request.url, request.company_name)

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        # יצירת אובייקט לשמירה
        snapshot = {
            "name": request.company_name,
            "url": request.url,
            "content": result,
            "created_at": datetime.now().isoformat()
        }

        # שמירה ב-MongoDB
        cloud_db.collection.insert_one(snapshot)

        # --- התיקון הקריטי ---
        # המרת ה-ObjectId למחרוזת כדי ש-FastAPI לא יקרוס
        snapshot["_id"] = str(snapshot["_id"])

        return {"status": "success", "data": snapshot}

    except Exception as e:
        print(f"Error in analyze_company: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/compare")
async def compare_analyses(request: CompareRequest):
    try:
        comparison_result = comparison_analyzer.analyze(
            old_text=request.old_text,
            new_text=request.new_text,
            context_label=request.context
        )
        return {"status": "success", "data": comparison_result}
    except Exception as e:
        print(f"Error in compare: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/companies")
async def get_all_companies():
    try:
        # שליפת כל הרשומות ומיונן מהחדש לישן
        cursor = cloud_db.collection.find().sort("created_at", -1)
        companies = list(cursor)

        # המרת ObjectId ל-String בכל הרשומות
        for c in companies:
            c["_id"] = str(c["_id"])

        return {"status": "success", "data": companies}
    except Exception as e:
        print(f"Error fetching companies: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch data: {str(e)}")


@app.get("/companies/{name}")
async def get_company_history(name: str):
    try:
        cursor = cloud_db.collection.find({"name": name}).sort("created_at", -1)
        history = list(cursor)

        # המרת ObjectId ל-String
        for h in history:
            h["_id"] = str(h["_id"])

        return {"status": "success", "data": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)