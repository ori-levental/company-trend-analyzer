from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from .strategies import IScraperStrategy, SimpleRequestsStrategy, SeleniumStrategy, WaybackMachineStrategy


class ScraperFactory:
    @staticmethod
    def _create_driver():
        """
        יצירת דפדפן כרום עם הגדרות אחידות לכל האסטרטגיות
        """
        options = webdriver.ChromeOptions()
        # אפשרויות למניעת שגיאות SSL וזיהוי בוטים בסיסי
        options.add_argument('--ignore-certificate-errors')
        options.add_argument('--ignore-ssl-errors')
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')

        # אם אתה רוצה שהדפדפן ירוץ ברקע (בלי חלון), תוריד את ההערה:
        # options.add_argument('--headless')

        # תחפושת לדפדפן (חשוב!)
        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

        service = Service(ChromeDriverManager().install())
        return webdriver.Chrome(service=service, options=options)

    @staticmethod
    def get_scraper(mode="requests", days_ago=365) -> IScraperStrategy:

        # 1. מצב סלניום רגיל (Live)
        if mode == "selenium" or mode is True:
            driver = ScraperFactory._create_driver()

            return SeleniumStrategy(driver)

        # 2. מצב ארכיון (Wayback) - כאן השינוי החשוב!
        elif mode == "wayback":
            # אנחנו יוצרים דפדפן גם לארכיון, כדי לאפשר את התיקון החכם
            driver = ScraperFactory._create_driver()
            return WaybackMachineStrategy(days_ago=days_ago, driver=driver)

        # 3. ברירת מחדל (Requests)
        else:
            return SimpleRequestsStrategy()