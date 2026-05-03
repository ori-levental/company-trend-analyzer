import json
import os
from datetime import datetime


class JsonDataManager:
    def __init__(self, storage_path="company_snapshots"):
        self.storage_path = storage_path
        if not os.path.exists(self.storage_path):
            os.makedirs(self.storage_path)

    def save_snapshot(self, company_name, clean_text, source_url, tag=""):
        """Save locally as a JSON file"""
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
        """Returns a list of all local analysis files"""
        return [os.path.join(self.storage_path, f) for f in os.listdir(self.storage_path) if f.endswith('.json')]

    def delete_company_files(self, company_name: str):
        """Delete all local files related to a specific company"""
        if not company_name: return 0
        count = 0
        try:
            # Normalize the name (spaces to underscores) to match the save format
            safe_name = company_name.replace(" ", "_")

            for filename in os.listdir(self.storage_path):
                # Check if the file belongs to the target company
                if filename.startswith(safe_name) and filename.endswith(".json"):
                    file_path = os.path.join(self.storage_path, filename)
                    os.remove(file_path)
                    count += 1
            print(f"🗑️ Deleted {count} local files for {company_name}")
            return count
        except Exception as e:
            print(f"❌ Local Delete Error: {e}")
            return 0