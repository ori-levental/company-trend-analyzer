from fastapi import FastAPI
from pymongo import MongoClient
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()

# חיבור למסד הנתונים (מקומי או בענן)
client = MongoClient("mongodb://localhost:27017/")
db = client["research_db"]
collection = db["companies"]

class CompanyData(BaseModel):
    name: str
    url: str
    data: dict  # כאן ייכנס ה-JSON מה-AI

@app.post("/upload_company")
async def upload_company(payload: CompanyData):
    # הוספת חותמת זמן ושמירה
    document = {
        "name": payload.name,
        "url": payload.url,
        "content": payload.data,
        "created_at": datetime.now()
    }
    # עדכון אם קיים (לפי שם) או יצירה חדשה
    collection.update_one({"name": payload.name}, {"$set": document}, upsert=True)
    return {"status": "success", "message": f"Data for {payload.name} saved."}

@app.get("/get_all_companies")
async def get_all_companies():
    # פונקציה שהתוכנית השנייה תפעיל כדי למשוך את הנתונים
    companies = list(collection.find({}, {"_id": 0}))
    return companies

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)