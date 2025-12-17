import os
from datetime import datetime
from dotenv import load_dotenv
from supabase import create_client, Client

# טעינת משתנים
load_dotenv()

class SupabaseClient:
    def __init__(self):
        print("🔌 Initializing Supabase Connection...")

        # שימוש בשמות המשתנים שלך (SUPERBASE)
        self.url = os.getenv("SUPERBASE_URL")
        self.key = os.getenv("SUPERBASE_KEY")
        self.table_name = "companies"
        self.client: Client = None

        if not self.url or not self.key:
            print("❌ Error: Missing keys in .env (SUPERBASE_URL / SUPERBASE_KEY)")
            return

        try:
            self.client = create_client(self.url, self.key)
            print("✅ Supabase Client Connected Successfully.")
        except Exception as e:
            print(f"❌ Failed to connect to Supabase: {e}")

    def save_analysis(self, company_name: str, url: str, data: dict):
        if not self.client:
            print("⚠️ Client not initialized.")
            return False

        payload = {
            "name": company_name,
            "url": url,
            "content": data,
            "updated_at": datetime.now().isoformat()
        }

        try:
            self.client.table(self.table_name).upsert(payload, on_conflict='name').execute()
            print(f"✅ Data Saved! ({company_name})")
            return True
        except Exception as e:
            print(f"❌ DB Upload Error: {e}")
            return False