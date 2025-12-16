from ScraperEngine.ScraperAPI import ScraperAPI
from ScraperEngine.ai_agent import AIAgent
from ScraperEngine.cleaner import HtmlCleaner
import time


class SmartCrawler:
    def __init__(self):
        self.scraper_api = ScraperAPI()  # הכלים (Scraper + BS4)
        self.agent = AIAgent()  # המוח
        self.cleaner = HtmlCleaner()  # עזר למציאת לינקים
        self.visited = set()

    def run(self, start_url: str, goal: str, max_steps=3):
        print(f"🚀 Starting AI Crawl for goal: {goal}")
        current_url = start_url
        final_data = {}

        for step in range(max_steps):
            if not current_url or current_url in self.visited:
                print("🛑 No valid URL or loop detected.")
                break

            print(f"\n--- Step {step + 1}: Visiting {current_url} ---")
            self.visited.add(current_url)

            # 1. קודם כל יוצרים את המשתנה result!
            result = self.scraper_api.scrape_url(current_url, force_dynamic=True)

            # בדיקת כישלון
            if not result.success:
                print(f"❌ Failed to fetch page: {result.error_message}")
                break

            # 2. עכשיו כשיש result, אפשר להדפיס אותו (הדיבאג)
            # ===================================================
            print("\n" + "👀" * 20)
            print("--- [DEBUG] RAW CLEAN TEXT PREVIEW ---")
            # אם יש טקסט, מדפיס 500 תווים ראשונים. אם אין, כותב EMPTY.
            print(result.clean_text[:500] if result.clean_text else "EMPTY TEXT")
            print("--- [END OF PREVIEW] ---")
            print("👀" * 20 + "\n")
            # ===================================================

            # 3. המשך הלוגיקה (AI)
            ai_decision = self.agent.analyze_page(result.clean_text, result.links, goal)

            if ai_decision:
                print(f"💡 AI Insight: {ai_decision.get('extracted_data')}")
                final_data.update(ai_decision.get('extracted_data', {}))

                if ai_decision.get('is_goal_complete'):
                    print("✅ AI decided the goal is complete!")
                    break

                # בחירת הלינק הבא
                next_link = ai_decision.get('next_url_to_visit')
                if next_link:
                    current_url = next_link
                else:
                    print("🤔 AI didn't find a good link to continue.")
                    break

            time.sleep(2)

        return final_data