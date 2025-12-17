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