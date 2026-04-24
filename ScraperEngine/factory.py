import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# --- Scraper strategies ---
from .strategies import IScraperStrategy, SimpleRequestsStrategy, SeleniumStrategy, WaybackMachineStrategy
from .base_analyzer import BaseAnalyzer


# Note: Removed WindowManager import to prevent crashes and Services imports to prevent circular imports

class ScraperFactory:
    """Factory for creating scraper tools for the 'Scraper'"""
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
    ]

    @staticmethod
    def _create_driver():
        options = webdriver.ChromeOptions()

        # --- Critical fix for hangs ---
        # 'eager' = stops loading once basic HTML (DOM) is available, does not wait for all scripts
        options.page_load_strategy = 'eager'

        # --- Performance improvement (block images) ---
        prefs = {"profile.managed_default_content_settings.images": 2}
        options.add_experimental_option("prefs", prefs)

        # Standard server options
        options.add_argument('--ignore-certificate-errors')
        options.add_argument('--ignore-ssl-errors')
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        # Fullscreen mode (helps prevent bot detection)
        options.add_argument("--start-maximized")

        # --- Anti-detection: Hide Selenium automation ---
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        # Random user agent selection
        if hasattr(ScraperFactory, 'USER_AGENTS'):
            options.add_argument(f"user-agent={random.choice(ScraperFactory.USER_AGENTS)}")

        service = Service(ChromeDriverManager().install())

        # Create and return driver (without WindowManager)
        return webdriver.Chrome(service=service, options=options)

    @staticmethod
    def get_scraper(mode="requests", days_ago=365) -> IScraperStrategy:
        """
        Returns the appropriate scraping strategy.
        """
        # Standard Selenium mode (Live)
        if mode == "selenium" or mode is True:
            return SeleniumStrategy(ScraperFactory._create_driver())

        # Archive mode (Wayback)
        elif mode == "wayback":
            # Pass driver so the strategy can access the complex URL
            return WaybackMachineStrategy(days_ago=days_ago, driver=ScraperFactory._create_driver())

        # Default (Requests)
        return SimpleRequestsStrategy()


class AnalyzerFactory:
    """Factory for creating comparison analyzers for the 'Analyst'"""

    @staticmethod
    def create_analyzer(provider: str, api_key: str) -> BaseAnalyzer:
        provider = provider.lower()

        # --- Lazy Import: Imports are done here to prevent server crashes ---
        if provider == "gemini":
            from .gemini_service import GeminiAnalyzer
            return GeminiAnalyzer(api_key)

        elif provider == "openai":
            from .openai_service import OpenAIAnalyzer
            return OpenAIAnalyzer(api_key)

        raise ValueError(f"Unknown provider type: {provider}")
