from .strategies import IScraperStrategy, SimpleRequestsStrategy, SeleniumStrategy

class ScraperFactory:
    @staticmethod
    def get_scraper(force_dynamic: bool) -> IScraperStrategy:
        if force_dynamic:
            return SeleniumStrategy()
        return SimpleRequestsStrategy()