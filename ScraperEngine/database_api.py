import os
from datetime import datetime
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from dotenv import load_dotenv
from bson.objectid import ObjectId  # <--- הוספה לטובת מחיקה לפי ID

load_dotenv()

class MongoDatabaseClient:
    def __init__(self):
        # וודא שהגדרת MONGODB_URI ב-.env
        self.uri = os.getenv("MONGODB_URI")
        if not self.uri:
            print("⚠️ MongoDB URI is missing in .env")
            self.client = None
            return

        try:
            self.client = MongoClient(self.uri, server_api=ServerApi('1'))
            self.db = self.client['crescendo_db']
            self.collection = self.db['companies']
            # בדיקת חיבור
            self.client.admin.command('ping')
            print("🍃 Successfully connected to MongoDB")
        except Exception as e:
            print(f"❌ MongoDB Connection Error: {e}")
            self.client = None

    def save_analysis(self, company_name: str, url: str, data: dict):
        """שמירה או עדכון של הניתוח (Upsert)"""
        if not self.client: return False

        payload = {
            "name": company_name,
            "url": url,
            "content": data,
            "updated_at": datetime.now().isoformat()
        }

        try:
            self.collection.update_one(
                {"name": company_name},
                {"$set": payload},
                upsert=True
            )
            print(f"✅ [MongoDB] Data saved for: {company_name}")
            return True
        except Exception as e:
            print(f"❌ [MongoDB Save Error]: {e}")
            return False

    def fetch_all_companies(self):
        """שליפת כל החברות מהענן"""
        if not self.client: return []
        try:
            return list(self.collection.find({}, {"_id": 0}))
        except Exception as e:
            print(f"❌ [MongoDB Fetch Error]: {e}")
            return []

    # --- תוספת עבור מחיקה ---
    def get_snapshot(self, snapshot_id: str):
        """שליפת מסמך בודד (כדי שנדע את שם החברה לפני המחיקה)"""
        if not self.client: return None
        try:
            return self.collection.find_one({"_id": ObjectId(snapshot_id)})
        except Exception as e:
            print(f"❌ MongoDB Find Error: {e}")
            return None

    def delete_snapshot(self, snapshot_id: str):
        """מחיקת מסמך לפי ID"""
        if not self.client: return False
        try:
            result = self.collection.delete_one({"_id": ObjectId(snapshot_id)})
            return result.deleted_count > 0
        except Exception as e:
            print(f"❌ MongoDB Delete Error: {e}")
            return False