from ScraperEngine.ScraperAPI import ScraperAPI
from ScraperEngine.ai_agent import AIAgent
from ScraperEngine.deep_researcher import DeepResearcher
from ScraperEngine.database_api import MongoDatabaseClient
from data_manager.JsonDataManager import JsonDataManager

# Initialize components
cloud_db = MongoDatabaseClient()  # Updated to MongoDB
local_db = JsonDataManager()      # Local connection
researcher = DeepResearcher(ScraperAPI(), AIAgent(), local_db)

# Run the test
company = "dell"
url = "https://www.dell.com/en-us"

print(f"🚀 Starting Test for {company}...")
result = researcher.run_research(url, company)

if "error" not in result:
    # Save to cloud directly from code
    cloud_db.save_analysis(company, url, result)
    print("✅ Test Completed: Data is in the Cloud!")
else:
    print(f"❌ Test Failed: {result['error']}")