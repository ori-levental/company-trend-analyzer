from .models import ScrapingResult
from .factory import ScraperFactory
from .cleaner import HtmlCleaner


class ScraperAPI:
    def __init__(self):
        self.cleaner = HtmlCleaner()

    def scrape_url(self, url: str, force_dynamic: bool = False, mode: str = "requests",
                   days_ago: int = 365 , timeout: int = 20) -> ScrapingResult:

        final_mode = "selenium" if force_dynamic else mode
        strategy = ScraperFactory.get_scraper(mode=final_mode, days_ago=days_ago, timeout=timeout, scroll_limit=4)
        try:
            # 1. שליפה
            raw_html, effective_url = strategy.fetch(url)

            # 2. ניקוי המידע (כולל חילוץ כותרות ושיפור טקסט)
            text = self.cleaner.clean(raw_html)

            # 3. חילוץ לינקים
            links = self.cleaner.extract_links(raw_html, effective_url)

            return ScrapingResult(
                url=effective_url,
                success=True,
                clean_text=text,
                links=links,
                method_used=final_mode
            )
        except Exception as e:
            return ScrapingResult(url=url, success=False, error_message=str(e))
        finally:
            # שחרור זיכרון: מוודא שהדפדפן נסגר בכל מקרה
            if hasattr(strategy, 'driver') and strategy.driver:
                try:
                    strategy.driver.quit()
                except:
                    pass