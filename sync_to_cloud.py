import json
import os
from ScraperEngine.database_api import MongoDatabaseClient


def run_bulk_sync():
    """
    Scans the local snapshots folder and uploads everything to MongoDB Cloud.
    Handles both list-based files and single-object files.
    """
    print("🔄 Starting Bulk Sync: Local Storage -> MongoDB Cloud...")

    # Initialize MongoDB connection
    db_cloud = MongoDatabaseClient()

    if not db_cloud.client:
        print("❌ Could not connect to MongoDB. Check your .env file and MONGODB_URI.")
        return

    storage_folder = "company_snapshots"

    if not os.path.exists(storage_folder):
        print(f"📁 Folder '{storage_folder}' not found. Nothing to sync.")
        return

    # List all JSON files in the directory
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

            # Flexible logic: handle list of snapshots or a single snapshot
            if isinstance(data, list):
                # If it's a list, take the last element (most recent)
                latest_snapshot = data[-1]
            else:
                # If it's a single object, use it directly
                latest_snapshot = data

            # Extract company name from filename
            # Example: github_deep_research_2025... -> github
            raw_name = filename.split('_')[0]
            company_name = raw_name.replace('.json', '')

            url = latest_snapshot.get('url', 'Unknown URL')

            # Extract analysis content (checks possible keys)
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