import json
import os
from datetime import datetime


class JsonDataManager:
    def __init__(self, storage_path="company_snapshots"):
        self.storage_path = storage_path
        if not os.path.exists(self.storage_path):
            os.makedirs(self.storage_path)

    def save_snapshot(self, company_name, clean_text, source_url, tag=""):
        """שמירה לוקלית כקובץ JSON"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{company_name}_{tag}_{timestamp}.json".replace(" ", "_")
        filepath = os.path.join(self.storage_path, filename)

        data = {
            "company": company_name,
            "url": source_url,
            "date": datetime.now().isoformat(),
            "analysis": json.loads(clean_text) if isinstance(clean_text, str) else clean_text
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return filepath

    def get_all_local_files(self):
        """מחזירה רשימה של כל קבצי הניתוח המקומיים"""
        return [os.path.join(self.storage_path, f) for f in os.listdir(self.storage_path) if f.endswith('.json')]

    # --- תוספת עבור מחיקה ---
    def delete_company_files(self, company_name: str):
        """מחיקת כל הקבצים המקומיים הקשורים לחברה מסוימת"""
        if not company_name: return 0
        count = 0
        try:
            # מנרמל את השם (רווחים לקווים תחתונים) כדי להתאים לפורמט השמירה
            safe_name = company_name.replace(" ", "_")

            for filename in os.listdir(self.storage_path):
                # בדיקה אם הקובץ שייך לחברה
                if filename.startswith(safe_name) and filename.endswith(".json"):
                    file_path = os.path.join(self.storage_path, filename)
                    os.remove(file_path)
                    count += 1
            print(f"🗑️ Deleted {count} local files for {company_name}")
            return count
        except Exception as e:
            print(f"❌ Local Delete Error: {e}")
            return 0