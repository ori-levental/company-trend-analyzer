from .models import ScrapingResult
from .factory import ScraperFactory
from .cleaner import HtmlCleaner


class ScraperAPI:
    def __init__(self):
        self.cleaner = HtmlCleaner()

    # תמיכה לאחור ב-force_dynamic, ותמיכה בחדש ב-mode
    def scrape_url(self, url: str, force_dynamic: bool = False, mode: str = "requests",
                   days_ago: int = 365) -> ScrapingResult:

        # אם נשלח True בשיטה הישנה - זה דורס הכל והופך לסלניום
        final_mode = "selenium" if force_dynamic else mode

        strategy = ScraperFactory.get_scraper(mode=final_mode, days_ago=days_ago)

        try:
            # 1. שליפה: מקבלים גם HTML וגם את הכתובת האפקטיבית (למשל כתובת הארכיון)
            raw_html, effective_url = strategy.fetch(url)

            # 2. ניקוי המידע
            text = self.cleaner.clean(raw_html)

            # 3. חילוץ לינקים - משתמשים ב-effective_url!
            # זה מה שגורם ללינקים בארכיון להישאר בארכיון
            links = self.cleaner.extract_links(raw_html, effective_url)

            return ScrapingResult(
                url=effective_url,  # שומרים את הכתובת האמיתית שנסרקה
                success=True,
                clean_text=text,
                links=links,
                method_used=final_mode
            )
        except Exception as e:
            return ScrapingResult(url=url, success=False, error_message=str(e))