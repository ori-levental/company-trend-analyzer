import os
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

from ScraperEngine.ScraperAPI import ScraperAPI
from ScraperEngine.ai_agent import AIAgent
from ScraperEngine.deep_researcher import DeepResearcher
from ScraperEngine.database_api import SupabaseClient
from data_manager.JsonDataManager import JsonDataManager

load_dotenv()
app = FastAPI()

# אתחול רכיבים מרכזיים
scraper = ScraperAPI()
ai_agent = AIAgent()
local_db = JsonDataManager()
cloud_db = SupabaseClient()
researcher = DeepResearcher(scraper, ai_agent, local_db)


class AnalysisRequest(BaseModel):
    company_name: str
    url: str


@app.post("/analyze")
async def analyze_company(request: AnalysisRequest):
    try:
        # 1. הרצת מחקר
        result = researcher.run_research(request.url, request.company_name)

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        # 2. שמירה אוטומטית לענן דרך הקוד (בלי דפדפן)
        cloud_db.save_analysis(request.company_name, request.url, result)

        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)