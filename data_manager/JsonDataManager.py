import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple


class JsonDataManager:
    def __init__(self, storage_folder="company_snapshots"):
        """
        מנהל את שמירת המידע המסונן (Clean Text Snapshots).
        כל חברה מקבלת קובץ JSON שמכיל את היסטוריית הטקסטים הנקיים שלה.
        """
        self.storage_folder = storage_folder
        if not os.path.exists(self.storage_folder):
            os.makedirs(self.storage_folder)

    def _get_file_path(self, company_name: str) -> str:
        # מנקה תווים בעייתיים כדי ליצור שם קובץ תקין
        clean_name = "".join(c for c in company_name if c.isalnum() or c in (' ', '-', '_')).strip()
        return os.path.join(self.storage_folder, f"{clean_name}.json")

    def save_snapshot(self, company_name: str, clean_text: str, source_url: str, tag: str = 'daily'):
        """
        שומר תמונת מצב חדשה של הטקסט המסונן.
        :param clean_text: הטקסט שהצייד ניקה (בלי HTML/JS).
        :param tag: תיוג הבדיקה ('daily', 'quarterly', 'manual').
        """
        file_path = self._get_file_path(company_name)

        # 1. טעינת היסטוריה קיימת
        snapshots = []
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    snapshots = json.load(f)
            except Exception:
                snapshots = []  # אם הקובץ ריק או פגום, מתחילים חדש

        # 2. יצירת הרשומה החדשה
        new_snapshot = {
            "id": len(snapshots) + 1,
            "timestamp": datetime.now().isoformat(),
            "tag": tag,
            "url": source_url,
            "content": clean_text  # כאן יושב הטקסט הנקי
        }

        # 3. הוספה לרשימה ושמירה
        snapshots.append(new_snapshot)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(snapshots, f, indent=4, ensure_ascii=False)

        print(f"💾 Snapshot saved for '{company_name}' [{tag}]")

    def get_comparison_data(self, company_name: str, compare_mode: str = 'latest') -> Tuple[
        Optional[str], Optional[str]]:
        """
        שולף את המידע עבור ה-AI.
        מחזיר צמד: (הטקסט_הישן, הטקסט_החדש)

        :param compare_mode:
            - 'latest': משווה את האחרון לזה שבא מיד לפניו (זיהוי שינוי מיידי).
            - 'quarterly': משווה את האחרון לבדיקה הרבעונית האחרונה (זיהוי שינוי אסטרטגי).
        """
        file_path = self._get_file_path(company_name)
        if not os.path.exists(file_path):
            return None, None

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                snapshots = json.load(f)

            if len(snapshots) < 2:
                return None, None  # אין מספיק היסטוריה להשוואה

            # החדש ביותר הוא תמיד האחרון
            new_text = snapshots[-1]['content']

            # מציאת הישן בהתאם למוד
            old_snapshot = None

            if compare_mode == 'quarterly':
                # מחפשים אחורה את ה-'quarterly' האחרון (שהוא לא הנוכחי)
                for snap in reversed(snapshots[:-1]):
                    if snap['tag'] == 'quarterly':
                        old_snapshot = snap
                        break

            # אם לא מצאנו (או שהמוד הוא latest), לוקחים פשוט את הקודם ברשימה
            if not old_snapshot:
                old_snapshot = snapshots[-2]

            return old_snapshot['content'], new_text

        except Exception as e:
            print(f"Error retrieving data for {company_name}: {e}")
            return None, None