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
    # 👇 התיקון שלך נמצא כאן: חייבים לקבל את ה-driver בבנייה
    def __init__(self, driver: webdriver):
        self.driver = driver

    def fetch(self, url: str) -> str:
        print(f"🕵️‍♂️ [Selenium] Navigating to {url}...")
        self.driver.get(url)

        # --- לוגיקת גלילה לאתרים מורכבים (Infinite Scroll) ---
        last_height = self.driver.execute_script("return document.body.scrollHeight")

        # מנסה לגלול 3 פעמים
        for i in range(3):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            print(f"⬇️ Scrolling down... ({i + 1}/3)")
            time.sleep(2)  # זמן המתנה לטעינת תוכן חדש

            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                # אם הגובה לא השתנה, הגענו לסוף
                break
            last_height = new_height
        # -----------------------------------------------------

        return self.driver.page_source