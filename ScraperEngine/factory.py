import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# --- עולם הצייד (Scraper) ---
from .strategies import IScraperStrategy, SimpleRequestsStrategy, SeleniumStrategy, WaybackMachineStrategy
from .base_analyzer import BaseAnalyzer


# הערה: הסרנו את הייבוא של WindowManager למניעת קריסות, ואת ה-Services למניעת טעינה מעגלית.

class ScraperFactory:
    """Factory ליצירת כלי סריקה עבור 'הצייד'"""
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
    ]

    @staticmethod
    def _create_driver():
        options = webdriver.ChromeOptions()

        # --- התיקון הקריטי לתקיעות ---
        # 'eager' = מפסיק לטעון ברגע שיש HTML בסיסי (DOM), לא מחכה לכל הסקריפטים
        options.page_load_strategy = 'eager'

        # --- שיפור ביצועים (חסימת תמונות) ---
        prefs = {"profile.managed_default_content_settings.images": 2}
        options.add_experimental_option("prefs", prefs)

        # הגדרות רגילות לשרת
        options.add_argument('--ignore-certificate-errors')
        options.add_argument('--ignore-ssl-errors')
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        # פתיחה במסך מלא (עוזר למנוע זיהוי כבוט)
        options.add_argument("--start-maximized")

        # --- Anti-detection: הסתרת העובדה שזה סלניום ---
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        # בחירת User-Agent רנדומלי
        if hasattr(ScraperFactory, 'USER_AGENTS'):
            options.add_argument(f"user-agent={random.choice(ScraperFactory.USER_AGENTS)}")

        service = Service(ChromeDriverManager().install())

        # יצירת הדרייבר והחזרתו (ללא WindowManager)
        return webdriver.Chrome(service=service, options=options)

    @staticmethod
    def get_scraper(mode="requests", days_ago=365) -> IScraperStrategy:
        """
        מחזיר את אסטרטגיית הסריקה המתאימה.
        """
        # מצב סלניום רגיל (Live)
        if mode == "selenium" or mode is True:
            return SeleniumStrategy(ScraperFactory._create_driver())

        # מצב ארכיון (Wayback)
        elif mode == "wayback":
            # כאן אנחנו מעבירים דרייבר כדי שהאסטרטגיה הפרימיטיבית תוכל לגשת ל-URL המורכב
            return WaybackMachineStrategy(days_ago=days_ago, driver=ScraperFactory._create_driver())

        # ברירת מחדל (Requests)
        return SimpleRequestsStrategy()


class AnalyzerFactory:
    """Factory ליצירת מנתחי השוואות עבור 'האנליסט'"""

    @staticmethod
    def create_analyzer(provider: str, api_key: str) -> BaseAnalyzer:
        provider = provider.lower()

        # --- Lazy Import: הייבוא מתבצע כאן כדי למנוע קריסה בעליית השרת ---
        if provider == "gemini":
            from .gemini_service import GeminiAnalyzer
            return GeminiAnalyzer(api_key)

        elif provider == "openai":
            from .openai_service import OpenAIAnalyzer
            return OpenAIAnalyzer(api_key)

        raise ValueError(f"Unknown provider type: {provider}")