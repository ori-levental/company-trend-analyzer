import json
import os
from ScraperEngine.database_api import SupabaseClient


def run_bulk_sync():
    """סורק את תיקיית הסנאפשוטים המקומית ומעלה הכל לענן"""
    print("🔄 Starting Bulk Sync: Local Storage -> Supabase Cloud...")

    db_cloud = SupabaseClient()
    storage_folder = "company_snapshots"

    if not os.path.exists(storage_folder):
        print(f"📁 Folder '{storage_folder}' not found.")
        return

    files = [f for f in os.listdir(storage_folder) if f.endswith('.json')]

    if not files:
        print("📁 No local files found to sync.")
        return

    for filename in files:
        path = os.path.join(storage_folder, filename)
        try:
            with open(path, 'r', encoding='utf-8') as f:
                snapshots = json.load(f)

            if not snapshots: continue

            # לוקחים את הנתונים מהסנאפשוט האחרון בקובץ
            latest = snapshots[-1]
            company_name = filename.replace('.json', '')
            url = latest.get('url', 'Unknown')
            analysis_data = latest.get('content')

            # שמירה לענן
            success = db_cloud.save_analysis(company_name, url, analysis_data)
            if success:
                print(f"✅ Successfully synced: {company_name}")
            else:
                print(f"⚠️ Failed to sync: {company_name}")

        except Exception as e:
            print(f"❌ Error processing {filename}: {e}")


if __name__ == "__main__":
    run_bulk_sync()