from requests import options
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from .strategies import IScraperStrategy, SimpleRequestsStrategy, SeleniumStrategy

class ScraperFactory:
    @staticmethod
    def get_scraper(force_dynamic: bool) -> IScraperStrategy:
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        if force_dynamic:
            return SeleniumStrategy(driver)
        return SimpleRequestsStrategy()