from ScraperEngine.ScraperAPI import ScraperAPI
from ScraperEngine.ai_agent import AIAgent
from ScraperEngine.deep_researcher import DeepResearcher
from ScraperEngine.database_api import SupabaseClient
from data_manager.JsonDataManager import JsonDataManager

# אתחול הרכיבים
cloud_db = SupabaseClient()  # חיבור לענן
local_db = JsonDataManager() # חיבור לוקלי
researcher = DeepResearcher(ScraperAPI(), AIAgent(), local_db)

# הרצת הטסט
company = "dell"
url = "https://www.dell.com/en-us"

print(f"🚀 Starting Test for {company}...")
result = researcher.run_research(url, company)

if "error" not in result:
    # שמירה לענן ישירות מהקוד
    cloud_db.save_analysis(company, url, result)
    print("✅ Test Completed: Data is in the Cloud!")
else:
    print(f"❌ Test Failed: {result['error']}")