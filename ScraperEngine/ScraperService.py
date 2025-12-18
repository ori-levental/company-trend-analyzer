# ScraperEngine/ScraperService.py

from .ScraperAPI import ScraperAPI  # <--- החזרנו את האימפורט הזה
from .ai_agent import AIAgent
from .deep_researcher import DeepResearcher
from .factory import ScraperFactory


class ScraperService:
    def __init__(self, data_manager):
        """
        השירות שמנהל את תהליך המחקר.
        """
        self.ai_agent = AIAgent()
        self.data_manager = data_manager

    def execute_research(self, url: str, company_name: str, mode="selenium", days_ago=0):
        """
        מריץ את המחקר עם האסטרטגיה המתאימה (Live או Wayback).
        """

        # 1. יצירת האסטרטגיה המתאימה דרך ה-Factory (למשל WaybackMachineStrategy)
        selected_strategy = ScraperFactory.get_scraper(mode=mode, days_ago=days_ago)

        # 2. יצירת ה-API wrapper והזרקת האסטרטגיה לתוכו
        # זה התיקון: DeepResearcher צריך את ה-API, לא את האסטרטגיה ישירות
        scraper_api = ScraperAPI()
        scraper_api.strategy = selected_strategy

        # 3. אתחול ה-DeepResearcher עם ה-API המעודכן
        researcher = DeepResearcher(scraper_api, self.ai_agent, self.data_manager)

        # 4. הרצת המחקר והחזרת התוצאה
        return researcher.run_research(url, company_name)