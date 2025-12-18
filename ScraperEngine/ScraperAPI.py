from .models import ScrapingResult
from .factory import ScraperFactory
from .cleaner import HtmlCleaner
import time


class ScraperAPI:
    def __init__(self):
        self.cleaner = HtmlCleaner()

    def scrape_url(self, url: str, force_dynamic: bool = False, mode: str = "requests",
                   days_ago: int = 365) -> ScrapingResult:

        final_mode = "selenium" if force_dynamic else mode
        strategy = ScraperFactory.get_scraper(mode=final_mode, days_ago=days_ago)

        try:
            # 1. שליפה
            print("🚀 Fetching raw data...")
            raw_html, effective_url = strategy.fetch(url)
            print(f"✅ Fetch complete. Size: {len(raw_html)} chars.")

            # 2. ניקוי המידע
            print("🧹 Cleaning HTML...")
            text = self.cleaner.clean(raw_html)
            print("✅ Cleaning complete.")

            # 3. חילוץ לינקים
            print("🔗 Extracting links...")
            links = self.cleaner.extract_links(raw_html, effective_url)
            print(f"✅ Extracted {len(links)} links.")

            return ScrapingResult(
                url=effective_url,
                success=True,
                clean_text=text,
                links=links,
                method_used=final_mode
            )
        except Exception as e:
            print(f"❌ Scraper API Error: {e}")
            return ScrapingResult(url=url, success=False, error_message=str(e))
        finally:
            # שחרור זיכרון: לוגיקת סגירה חסינת-תקלות
            if hasattr(strategy, 'driver') and strategy.driver:
                print("🛑 Closing driver...")
                try:
                    # מנסים לסגור יפה
                    strategy.driver.quit()
                except Exception as e:
                    print(f"⚠️ Standard quit failed ({e}). Forcing kill...")
                    try:
                        # אם הדרייבר זומבי, הורגים את התהליך בכוח
                        strategy.driver.service.process.kill()
                    except:
                        pass
                print("🏁 Driver closed.")