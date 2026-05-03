from .models import ScrapingResult
from .factory import ScraperFactory
from .cleaner import HtmlCleaner


class ScraperAPI:
    def __init__(self):
        self.cleaner = HtmlCleaner()

    def scrape_url(self, url: str, force_dynamic: bool = False, mode: str = "requests",
                   days_ago: int = 365) -> ScrapingResult:

        final_mode = "selenium" if force_dynamic else mode
        strategy = ScraperFactory.get_scraper(mode=final_mode, days_ago=days_ago)

        try:
            # 1. Fetch raw data
            raw_html, effective_url = strategy.fetch(url)

            # 2. Clean data (extract headers and optimize text)
            text = self.cleaner.clean(raw_html)

            # 3. Extract links
            links = self.cleaner.extract_links(raw_html, effective_url)
            print(links)

            return ScrapingResult(
                url=effective_url,
                success=True,
                clean_text=text,
                links=links,
                method_used=final_mode
            )
        except Exception as e:
            print(e)
            return ScrapingResult(url=url, success=False, error_message=str(e))
        finally:
            # Memory cleanup: Ensure the browser is always closed
            if hasattr(strategy, 'driver') and strategy.driver:
                try:
                    strategy.driver.quit()
                except Exception:
                    pass