import requests
import time
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.common.exceptions import TimeoutException


# --- Interfaces ---
class IScraperStrategy(ABC):
    @abstractmethod
    def fetch(self, url: str) -> tuple[str, str]:
        pass


# --- Strategy 1: Fast Fetch (Requests) ---
class SimpleRequestsStrategy(IScraperStrategy):
    def fetch(self, url: str) -> tuple[str, str]:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        # Implemented a tuple for timeout (connect_timeout, read_timeout) to prevent hanging
        response = requests.get(url, headers=headers, timeout=(5, 15))
        response.raise_for_status()
        return response.text, response.url


# --- Strategy 2: Full Render (Selenium) ---
class SeleniumStrategy(IScraperStrategy):
    def __init__(self, driver: webdriver, scroll_timeout: int = 10, scroll_limit: int = 3):
        self.driver = driver
        self.total_timeout = scroll_timeout
        self.scroll_limit = scroll_limit

    def fetch(self, url: str) -> tuple[str, str]:
        print(f"🕵️‍♂️ [Selenium] Starting fetch for {url} (Total Budget: {self.total_timeout}s)...")

        start_time = time.time()

        self.driver.set_page_load_timeout(self.total_timeout)
        self.driver.set_script_timeout(self.total_timeout)

        # 1. Load Page
        try:
            self.driver.get(url)
        except TimeoutException:
            print("🛑 Page load timed out (Hard Stop)! forcing window.stop()...")
            try:
                self.driver.execute_script("window.stop();")
            except Exception:
                pass
        except Exception as e:
            print(f"⚠️ General loading error: {e}")
            return "", url

        # 2. Scrolling
        elapsed = time.time() - start_time
        remaining_time = self.total_timeout - elapsed

        # Skip scrolling if time budget is nearly exhausted
        if remaining_time > 2:
            print(f"⏳ Page loaded. Scrolling budget: {int(remaining_time)}s")
            for i in range(self.scroll_limit):
                if (time.time() - start_time) > self.total_timeout:
                    break
                try:
                    # Small scroll increments to prevent overloading
                    self.driver.execute_script("window.scrollBy(0, 700);")
                    time.sleep(1)
                except Exception:
                    break

        print("✅ Fetch complete. Cutting and extracting HTML...")
        return self._safe_get_source(url)

    def _safe_get_source(self, original_url):
        """
        Extracts HTML via JavaScript to prevent Python memory crashes on large pages.
        """
        try:
            # Halt all background loading before extraction
            try:
                self.driver.execute_script("window.stop();")
            except Exception:
                pass

            # JS script to slice HTML if it exceeds 2MB limit
            safe_extract_script = """
                var html = document.documentElement.outerHTML;
                if (html.length > 2000000) { 
                    return html.substring(0, 2000000); 
                }
                return html;
            """

            print("✂️ Executing JS slice...")
            src = self.driver.execute_script(safe_extract_script)

            if not src:
                print("⚠️ JS returned empty, trying fallback...")
                src = self.driver.page_source

            print(f"📦 Successfully extracted {len(src)} chars.")
            return src, self.driver.current_url

        except Exception as e:
            print(f"❌ Critical Extraction Error: {e}")
            return "", original_url


# --- Strategy 3: Time Machine (Wayback Machine) ---
class WaybackMachineStrategy(IScraperStrategy):
    def __init__(self, days_ago: int = 365, driver: webdriver = None):
        self.days_ago = days_ago
        self.driver = driver

    def fetch(self, url: str) -> tuple[str, str]:
        # 1. Calculate Target Date
        target_date = datetime.now() - timedelta(days=self.days_ago)

        # Generate 14-digit timestamp: YYYYMMDDHHMMSS
        timestamp = target_date.strftime('%Y%m%d%H%M%S')

        print(f"⏳ [Wayback] Constructing URL for date: {target_date.date()}...")

        # 2. Construct Direct URLs
        # raw_url: Clean content (with id_ modifier)
        # view_url: Standard view format for reports
        base_archive = "https://web.archive.org/web"
        raw_url = f"{base_archive}/{timestamp}id_/{url}"
        view_url = f"{base_archive}/{timestamp}/{url}"

        print(f"🔗 Forced Snapshot URL: {view_url}")

        try:
            # 3. Attempt 1: Selenium (If driver is provided)
            if self.driver:
                print(f"🕵️‍♂️ [Attempt 1] Selenium with Optimized URL...")
                selenium_strategy = SeleniumStrategy(self.driver, scroll_timeout=20, scroll_limit=1)
                src, final_url = selenium_strategy.fetch(raw_url)

                # Validate content length to ensure it's not a short error page
                if len(src) > 500:
                    return src, view_url

                print(f"⚠️ Warning: Selenium page seems empty or failed. Switching to Rescue Mode...")

            # 4. Attempt 2: Requests (Fallback)
            print("🔄 [Rescue] Fetching via Requests...")

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }

            # Attempt raw content URL
            fallback_res = requests.get(raw_url, headers=headers, timeout=(5, 20))

            # Fallback to standard URL if raw fetch fails or returns insufficient content
            if fallback_res.status_code != 200 or len(fallback_res.text) < 500:
                print("⚠️ Raw link failed, trying standard link...")
                fallback_res = requests.get(view_url, headers=headers, timeout=(5, 25))

            if len(fallback_res.text) > 500:
                return fallback_res.text, view_url
            else:
                raise Exception(f"Final fetch failed. Only {len(fallback_res.text)} chars retrieved.")

        except Exception as e:
            raise Exception(f"Wayback Manual Construction Error: {str(e)}")