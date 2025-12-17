# ScraperEngine/ScraperService.py

from .ScraperAPI import ScraperAPI
from .ai_agent import AIAgent
from .deep_researcher import DeepResearcher


class ScraperService:
    def __init__(self, data_manager):
        """
        עוטף את לוגיקת הצייד (Scraper Engine).
        מקבל את data_manager מבחוץ כדי לאפשר שמירה מקומית כחלק מהתהליך (כפי שהיה במקור).
        """
        self.scraper = ScraperAPI()
        self.ai_agent = AIAgent()
        self.data_manager = data_manager

        # אתחול החוקר שמחבר את הסורק, הסוכן והדאטה-מנג'ר
        self.researcher = DeepResearcher(self.scraper, self.ai_agent, self.data_manager)

    def execute_research(self, url: str, company_name: str):
        """
        הפונקציה היחידה שהעולם החיצוני צריך להכיר.
        מריצה את המחקר ומחזירה את התוצאה.
        """
        return self.researcher.run_research(url, company_name)