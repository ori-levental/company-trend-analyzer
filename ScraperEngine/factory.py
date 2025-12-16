from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from .strategies import IScraperStrategy, SimpleRequestsStrategy, SeleniumStrategy



class ScraperFactory:
    @staticmethod
    def get_scraper(force_dynamic=False):
        if force_dynamic:
            # 1. יצירת האובייקט (כאן הסוגריים חובה!)
            options = webdriver.ChromeOptions()

            # הגדרות
            options.add_argument('--ignore-certificate-errors')
            options.add_argument('--ignore-ssl-errors')
            # options.add_argument('--headless')

            # התקנת הדרייבר
            service = Service(ChromeDriverManager().install())

            # 2. שימוש באובייקט (כאן הסוגריים אסורים!)
            # 👇 שים לב: options=options (בלי סוגריים בסוף)
            driver = webdriver.Chrome(service=service, options=options)

            return SeleniumStrategy(driver)

        else:
            return SimpleRequestsStrategy()