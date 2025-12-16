import requests
import time
from abc import ABC, abstractmethod
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


class IScraperStrategy(ABC):
    @abstractmethod
    def fetch(self, url: str) -> str:
        pass


# גלישה מהירה (ללא דפדפן)
class SimpleRequestsStrategy(IScraperStrategy):
    def fetch(self, url: str) -> str:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text


# גלישה מלאה (דפדפן וירטואלי)
class SeleniumStrategy(IScraperStrategy):
    def fetch(self, url: str) -> str:
        options = Options()
        options.add_argument('--headless')  # חובה לשרתים/API - לא פותח חלון
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)

        try:
            driver.get(url)
            time.sleep(3)  # המתנה לטעינת React/Angular
            return driver.page_source
        finally:
            driver.quit()