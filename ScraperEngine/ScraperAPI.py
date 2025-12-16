from .models import ScrapingResult
from .factory import ScraperFactory
from .cleaner import HtmlCleaner


class ScraperAPI:
    def __init__(self):
        self.cleaner = HtmlCleaner()

    def scrape_url(self, url: str, force_dynamic: bool = False) -> ScrapingResult:
        """
        Main Entry Point: מקבל URL ומחזיר אובייקט תוצאה נקי.
        """
        try:
            # 1. בחירת כלי והבאת ה-HTML
            strategy = ScraperFactory.get_scraper(force_dynamic)
            raw_html = strategy.fetch(url)

            # 2. ניקוי המידע
            text = self.cleaner.clean(raw_html)

            return ScrapingResult(
                url=url,
                success=True,
                clean_text=text,
                method_used="Selenium" if force_dynamic else "Requests"
            )

        except Exception as e:
            # טיפול בשגיאות (Fallback אפשרי כאן בעתיד)
            return ScrapingResult(
                url=url,
                success=False,
                error_message=str(e),
                method_used="Error"
            )