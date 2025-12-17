import os
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()


class SupabaseClient:
    def __init__(self):
        self.url = os.getenv("SUPERBASE_URL")
        self.key = os.getenv("SUPERBASE_KEY")
        self.table_name = "companies"
        self.client: Client = None

        if self.url and self.key:
            try:
                self.client = create_client(self.url, self.key)
            except Exception as e:
                print(f"❌ Connection error: {e}")

    def save_analysis(self, company_name: str, url: str, data: dict):
        """שומר ניתוח ישירות לענן"""
        if not self.client: return False

        payload = {
            "name": company_name,
            "url": url,
            "content": data,
            "updated_at": datetime.now().isoformat()
        }
        try:
            self.client.table(self.table_name).upsert(payload).execute()
            return True
        except Exception as e:
            print(f"❌ Save error: {e}")
            return False

    def fetch_all_companies(self):
        """שולף את כל החברות מהענן"""
        if not self.client: return []
        try:
            res = self.client.table(self.table_name).select("*").execute()
            return res.data
        except Exception as e:
            print(f"❌ Fetch error: {e}")
            return []