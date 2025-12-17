import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from .strategies import IScraperStrategy, SimpleRequestsStrategy, SeleniumStrategy, WaybackMachineStrategy


class ScraperFactory:
    # רשימת זהויות משתנה למניעת חסימות
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/115.0"
    ]

    @staticmethod
    def _create_driver():
        options = webdriver.ChromeOptions()

        # --- התיקון הקריטי לתקיעות ---
        # 'eager' = מפסיק לטעון ברגע שיש HTML בסיסי (DOM), לא מחכה לכל הסקריפטים
        options.page_load_strategy = 'eager'
        # -----------------------------

        # --- שיפור ביצועים (חסימת תמונות) ---
        # זה מאיץ את הטעינה פי 3 באתרי חדשות וחוסך רוחב פס
        prefs = {"profile.managed_default_content_settings.images": 2}
        options.add_experimental_option("prefs", prefs)

        # הגדרות רגילות לשרת
        options.add_argument('--ignore-certificate-errors')
        options.add_argument('--ignore-ssl-errors')
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        # 1. ביטול דגל האוטומציה שגוגל בודק
        options.add_argument("--disable-blink-features=AutomationControlled")

        # 2. הסתרת העובדה שזה סלניום
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        # 3. גודל מסך אמיתי (בוטים לרוב רצים בלי מסך מוגדר)
        options.add_argument("window-size=1920,1080")
        # אופציונלי: ריצה ברקע (מומלץ לשרתים)
        # options.add_argument("--headless=new")

        # Anti-detection: גורם לדפדפן להיראות פחות כמו בוט
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        # ביטול "Chrome is being controlled by automated test software"
        options.add_argument("--disable-blink-features=AutomationControlled")

        # בחירת User-Agent רנדומלי
        if hasattr(ScraperFactory, 'USER_AGENTS'):
            options.add_argument(f"user-agent={random.choice(ScraperFactory.USER_AGENTS)}")

        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)

    @staticmethod
    def get_scraper(mode="requests", days_ago=365, timeout=15, scroll_limit=3) -> IScraperStrategy:
        if mode == "selenium" or mode is True:
            # --- השינוי כאן: העברת ה-scroll_limit לאסטרטגיה ---
            return SeleniumStrategy(ScraperFactory._create_driver(), scroll_limit=scroll_limit)
        elif mode == "wayback":
            return WaybackMachineStrategy(days_ago=days_ago, driver=ScraperFactory._create_driver())
        return SimpleRequestsStrategy()