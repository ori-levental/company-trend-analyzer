from .models import ScrapingResult
from .factory import ScraperFactory
from .cleaner import HtmlCleaner


class ScraperAPI:
    def __init__(self):
        self.cleaner = HtmlCleaner()

    def scrape_url(self, url: str, force_dynamic: bool = False) -> ScrapingResult:
        strategy = ScraperFactory.get_scraper(force_dynamic)

        try:
            raw_html = strategy.fetch(url)

            # 2. ניקוי המידע
            text = self.cleaner.clean(raw_html)

            links = self.cleaner.extract_links(raw_html, url)

            return ScrapingResult(
                url=url,
                success=True,
                clean_text=text,
                links=links,  # 👈 וודא שזה נכנס לתוך התוצאה
                method_used="Selenium" if force_dynamic else "Requests"
            )
        except Exception as e:
            return ScrapingResult(url=url, success=False, error_message=str(e))