import json
import os
from ScraperEngine.database_api import MongoDatabaseClient


def run_bulk_sync():
    """
    סורק את תיקיית הסנאפשוטים המקומית ומעלה הכל ל-MongoDB Cloud.
    מטפל גם בקבצים שהם רשימה וגם בקבצים שהם אובייקט בודד.
    """
    print("🔄 Starting Bulk Sync: Local Storage -> MongoDB Cloud...")

    # אתחול החיבור למונגו
    db_cloud = MongoDatabaseClient()

    # בדיקה שהחיבור הצליח לפני שמתחילים
    if not db_cloud.client:
        print("❌ Could not connect to MongoDB. Check your .env file and MONGODB_URI.")
        return

    storage_folder = "company_snapshots"

    if not os.path.exists(storage_folder):
        print(f"📁 Folder '{storage_folder}' not found. Nothing to sync.")
        return

    # רשימת כל קבצי ה-JSON בתיקייה
    files = [f for f in os.listdir(storage_folder) if f.endswith('.json')]

    if not files:
        print("📁 No local files found to sync.")
        return

    sync_count = 0
    fail_count = 0

    for filename in files:
        path = os.path.join(storage_folder, filename)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            if not data:
                continue

            # לוגיקה גמישה: טיפול ברשימה של סנאפשוטים או בסנאפשוט בודד
            if isinstance(data, list):
                # אם זו רשימה, ניקח את האיבר האחרון (הכי מעודכן)
                latest_snapshot = data[-1]
            else:
                # אם זה אובייקט בודד (כמו ב-GitHub ו-Monday), ניקח אותו כפי שהוא
                latest_snapshot = data

            # חילוץ שם החברה מתוך שם הקובץ
            # דוגמה: github_deep_research_2025... -> github
            raw_name = filename.split('_')[0]
            company_name = raw_name.replace('.json', '')

            url = latest_snapshot.get('url', 'Unknown URL')

            # חילוץ תוכן הניתוח (בודק את כל המפתחות האפשריים)
            analysis_data = latest_snapshot.get('analysis') or latest_snapshot.get('content')

            if analysis_data:
                print(f"📤 Syncing {company_name}...")
                success = db_cloud.save_analysis(company_name, url, analysis_data)
                if success:
                    print(f"✅ Successfully synced {company_name}")
                    sync_count += 1
                else:
                    print(f"❌ MongoDB rejected {company_name}")
                    fail_count += 1
            else:
                print(f"⚠️ No analysis data found in {filename}, skipping.")

        except Exception as e:
            print(f"❌ Error processing {filename}: {e}")
            fail_count += 1

    print("\n--- Sync Summary ---")
    print(f"✨ Successfully synced: {sync_count}")
    print(f"❌ Failed/Skipped: {fail_count}")
    print("--------------------")


if __name__ == "__main__":
    run_bulk_sync()