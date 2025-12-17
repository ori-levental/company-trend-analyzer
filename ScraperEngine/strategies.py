import requests
import time
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By  # <--- חשוב מאוד!
from selenium.common.exceptions import TimeoutException, WebDriverException  # ודא שזה מיובא

# --- הממשק ---
class IScraperStrategy(ABC):
    @abstractmethod
    def fetch(self, url: str) -> tuple[str, str]:
        pass


# --- אסטרטגיה 1: גלישה מהירה (Requests) ---
class SimpleRequestsStrategy(IScraperStrategy):
    def fetch(self, url: str) -> tuple[str, str]:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        return response.text, response.url


# --- אסטרטגיה 2: גלישה מלאה (Selenium) ---
class SeleniumStrategy(IScraperStrategy):
    def __init__(self, driver: webdriver, timeout: int = 20, scroll_limit: int = 3):
        self.driver = driver
        self.timeout = timeout
        self.scroll_limit = scroll_limit

    def fetch(self, url: str) -> tuple[str, str]:
        start_time = time.time()
        print(f"🕵️‍♂️ [Selenium Deep] Navigating to {url}...")

        try:
            self.driver.get(url)
        except Exception:
            pass  # מתעלמים משגיאות בגלל ה-eager strategy

        # --- שינוי קריטי 1: זמן "התארגנות" (Warm-up) ---
        # במקום לבדוק אם יש טקסט ולברוח, אנחנו מכריחים אותו לחכות.
        # זה נותן לאתרים כבדים (React/Angular) זמן לצייר את התוכן הראשוני.
        print("⏳ Waiting 4s for initial JS rendering...")
        time.sleep(4)

        # --- לוגיקת גלילה עמוקה ---
        print("📜 Starting slow & deep scroll...")

        try:
            for i in range(self.scroll_limit):
                # 1. בדיקת "שעון עצר"
                # אם עברנו את הזמן המוקצב - עוצרים
                if time.time() - start_time > self.timeout:
                    print(f"🛑 Global timeout limit ({self.timeout}s) reached. Stopping.")
                    break

                # 2. ביצוע הגלילה
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

                # --- שינוי קריטי 2: המתנה ארוכה יותר בין גלילות ---
                # במקום 1 שניה (שהיא מהירה מדי לטעינת תוכן חדש), נחכה 3.5 שניות.
                # זה מאפשר ל"עיגול הטעינה" למטה לסיים ולהביא עוד טקסט.
                time.sleep(3.5)

        except WebDriverException:
            print("⚠️ Browser communication error (Page busy), stopping scroll.")

        # מחזירים את התוצאה הסופית שנאספה
        return self.driver.page_source, self.driver.current_url

# --- אסטרטגיה 3: מכונת הזמן (Wayback Machine) ---
class WaybackMachineStrategy(IScraperStrategy):
    def __init__(self, days_ago: int = 365, driver: webdriver = None):
        self.days_ago = days_ago
        self.driver = driver
        self.api_url = "http://archive.org/wayback/available"

    def fetch(self, url: str) -> tuple[str, str]:
        target_date = datetime.now() - timedelta(days=self.days_ago)
        timestamp = target_date.strftime('%Y%m%d')
        print(f"⏳ [Wayback] Searching for version from {target_date.date()}...")

        try:
            # 1. מציאת הלינק
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
            params = {'url': url, 'timestamp': timestamp}

            response = requests.get(self.api_url, params=params, headers=headers, timeout=10)
            data = response.json()

            if 'archived_snapshots' not in data or 'closest' not in data['archived_snapshots']:
                raise Exception("No historical snapshot found")

            original_snapshot = data['archived_snapshots']['closest']['url']
            print(f"✅ Found snapshot: {original_snapshot}")

            # יצירת כתובת RAW
            if "id_/" not in original_snapshot:
                raw_url = original_snapshot.replace("/http", "id_/http", 1)
            else:
                raw_url = original_snapshot

            # 2. ניסיון סלניום
            if self.driver:
                print(f"🕵️‍♂️ [Attempt 1] Selenium with Optimized URL...")
                try:
                    self.driver.get(raw_url)
                    time.sleep(4)

                    visible_text = ""
                    try:
                        visible_text = self.driver.find_element(By.TAG_NAME, "body").text
                    except:
                        pass

                    print(f"📊 Quality Check: {len(visible_text)} chars visible.")

                    if len(visible_text) > 500:
                        return self.driver.page_source, original_snapshot

                    print(f"⚠️ Warning: Selenium page seems empty. Switching to Rescue Mode...")
                except Exception:
                    pass

            # 3. גלגל הצלה (Requests)
            print("🔄 [Rescue] Fetching via Requests...")
            fallback_res = requests.get(raw_url, headers=headers, timeout=20)

            if fallback_res.status_code != 200 or len(fallback_res.text) < 500:
                print(f"⚠️ Raw URL yielded only {len(fallback_res.text)} chars. Falling back to Standard URL...")
                fallback_res = requests.get(original_snapshot, headers=headers, timeout=25)

            if len(fallback_res.text) > 500:
                return fallback_res.text, original_snapshot
            else:
                raise Exception(f"Final fetch failed. Only {len(fallback_res.text)} chars retrieved.")

        except Exception as e:
            raise Exception(f"Wayback Error: {str(e)}")