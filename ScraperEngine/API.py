import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from dotenv import load_dotenv

from ScraperEngine.ScraperAPI import ScraperAPI
from ScraperEngine.ai_agent import AIAgent
from ScraperEngine.deep_researcher import DeepResearcher
from ScraperEngine.database_api import MongoDatabaseClient
from data_manager.JsonDataManager import JsonDataManager

load_dotenv()
app = FastAPI()

# --- הגדרות CORS (הכרחי לחיבור ל-Frontend) ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # מאפשר גישה מכל מקור (מומלץ להגביל בייצור ל-URL של ה-UI)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- אתחול רכיבים ---
scraper = ScraperAPI()
ai_agent = AIAgent()
local_db = JsonDataManager()
cloud_db = MongoDatabaseClient()
researcher = DeepResearcher(scraper, ai_agent, local_db)


class AnalysisRequest(BaseModel):
    company_name: str
    url: str


# --- Endpoint: הרצת ניתוח חדש ---
@app.post("/analyze")
async def analyze_company(request: AnalysisRequest):
    try:
        # 1. הרצת המחקר האסטרטגי
        result = researcher.run_research(request.url, request.company_name)

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        # 2. שמירה לענן (MongoDB)
        cloud_db.save_analysis(request.company_name, request.url, result)

        return {"status": "success", "data": result}
    except Exception as e:
        print(f"Error in analyze_company: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# --- Endpoint: שליפת כל ההיסטוריה ל-Dashboard ---
@app.get("/companies")
async def get_all_companies():
    try:
        # שליפת רשימת כל החברות שנותחו מה-Database
        companies = cloud_db.fetch_all_companies()
        return {"status": "success", "data": companies}
    except Exception as e:
        print(f"Error fetching companies: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch data: {str(e)}")


# הרצה מקומית
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)