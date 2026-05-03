from .ScraperAPI import ScraperAPI
from .ai_agent import AIAgent
from .deep_researcher import DeepResearcher
from .factory import ScraperFactory


class ScraperService:
    """
    Service orchestrating the research process.
    """
    def __init__(self, data_manager):
        self.ai_agent = AIAgent()
        self.data_manager = data_manager

    def execute_research(self, url: str, company_name: str, mode="selenium", days_ago=0):
        """
        Executes research using the appropriate strategy (Live or Wayback).
        """
        # 1. Instantiate the appropriate strategy via Factory
        selected_strategy = ScraperFactory.get_scraper(mode=mode, days_ago=days_ago)

        # 2. Inject strategy into the API wrapper
        scraper_api = ScraperAPI()
        scraper_api.strategy = selected_strategy

        # 3. Initialize DeepResearcher with the configured API
        researcher = DeepResearcher(scraper_api, self.ai_agent, self.data_manager)

        # 4. Run research and return results
        return researcher.run_research(url, company_name)