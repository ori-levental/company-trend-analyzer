import requests
import time
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, WebDriverException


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
    def __init__(self, driver: webdriver, scroll_timeout: int = 10, scroll_limit: int = 3):
        self.driver = driver
        self.total_timeout = scroll_timeout
        self.scroll_limit = scroll_limit

    def fetch(self, url: str) -> tuple[str, str]:
        print(f"🕵️‍♂️ [Selenium] Starting fetch for {url} (Total Budget: {self.total_timeout}s)...")

        start_time = time.time()

        self.driver.set_page_load_timeout(self.total_timeout)
        self.driver.set_script_timeout(self.total_timeout)

        # 1. טעינה
        try:
            self.driver.get(url)
        except TimeoutException:
            print("🛑 Page load timed out (Hard Stop)! forcing window.stop()...")
            try:
                self.driver.execute_script("window.stop();")
            except:
                pass
        except Exception as e:
            print(f"⚠️ General loading error: {e}")
            return "", url

        # 2. גלילה
        elapsed = time.time() - start_time
        remaining_time = self.total_timeout - elapsed

        # אם נשאר מעט זמן, מדלגים על גלילה והולכים ישר לחילוץ
        if remaining_time > 2:
            print(f"⏳ Page loaded. Scrolling budget: {int(remaining_time)}s")
            for i in range(self.scroll_limit):
                if (time.time() - start_time) > self.total_timeout:
                    break
                try:
                    # גלילה קטנה יותר כדי לא להעמיס
                    self.driver.execute_script("window.scrollBy(0, 700);")
                    time.sleep(1)
                except:
                    break

        print("✅ Fetch complete. Cutting and extracting HTML...")
        return self._safe_get_source(url)

    def _safe_get_source(self, original_url):
        """
        הפתרון היצירתי: חיתוך ה-HTML בתוך ה-JS לפני השליחה לפייתון.
        """
        try:
            # 1. קודם כל עוצרים הכל
            try:
                self.driver.execute_script("window.stop();")
            except:
                pass

            # 2. הסקריפט הזה לוקח את ה-HTML, בודק אם הוא ענק, ואם כן - חותך אותו
            # זה מונע את התקיעה בהעברה לפייתון
            safe_extract_script = """
                var html = document.documentElement.outerHTML;
                if (html.length > 2000000) { // מגבלת 2 מגה בייט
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
            # במקרה חירום קיצוני - מחזיר סטרינג ריק כדי לא לתקוע את התוכנית
            return "", original_url


# --- אסטרטגיה 3: מכונת הזמן (Wayback Machine) ---
class WaybackMachineStrategy(IScraperStrategy):
    def __init__(self, days_ago: int = 365, driver: webdriver = None):
        self.days_ago = days_ago
        self.driver = driver
        # אין צורך ב-api_url כי אנחנו מרכיבים את הכתובת לבד

    def fetch(self, url: str) -> tuple[str, str]:
        # 1. חישוב התאריך הרצוי
        target_date = datetime.now() - timedelta(days=self.days_ago)

        # יצירת Timestamp מלא (14 ספרות) - YYYYMMDDHHMMSS
        # אנחנו לוקחים את השעה הנוכחית, או שאפשר לקבוע 000000
        timestamp = target_date.strftime('%Y%m%d%H%M%S')

        print(f"⏳ [Wayback] Constructing URL for date: {target_date.date()}...")

        # 2. הרכבת הכתובת בצורה ישירה ("hardcoded")
        # raw_url = כתובת לתוכן נקי (עם id_)
        # view_url = כתובת לתצוגה רגילה (בלי id_) - לשימוש בדוחות

        base_archive = "https://web.archive.org/web"

        # פורמט: https://web.archive.org/web/20241218000430id_/http://example.com/
        raw_url = f"{base_archive}/{timestamp}id_/{url}"
        view_url = f"{base_archive}/{timestamp}/{url}"

        print(f"🔗 Forced Snapshot URL: {view_url}")

        try:
            # 3. ניסיון ראשון: Selenium (אם קיים דרייבר)
            if self.driver:
                print(f"🕵️‍♂️ [Attempt 1] Selenium with Optimized URL...")
                # שימוש באסטרטגיית סלניום קיימת כדי לטעון את הכתובת שיצרנו
                selenium_strategy = SeleniumStrategy(self.driver, scroll_timeout=20, scroll_limit=1)
                src, final_url = selenium_strategy.fetch(raw_url)

                # בדיקה שהתוכן הגיוני (לא דף שגיאה קצר של הארכיון)
                if len(src) > 500:
                    # מחזירים את התוכן ואת ה-view_url היפה
                    return src, view_url

                print(f"⚠️ Warning: Selenium page seems empty or failed. Switching to Rescue Mode...")

            # 4. ניסיון שני: Requests (גיבוי)
            print("🔄 [Rescue] Fetching via Requests...")

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }

            # מנסים לגשת לכתובת ה-raw
            fallback_res = requests.get(raw_url, headers=headers, timeout=20)

            # אם נכשל או חזר קצר מדי, מנסים את הכתובת הרגילה (לפעמים הארכיון עושה הפניה)
            if fallback_res.status_code != 200 or len(fallback_res.text) < 500:
                print("⚠️ Raw link failed, trying standard link...")
                fallback_res = requests.get(view_url, headers=headers, timeout=25)

            if len(fallback_res.text) > 500:
                return fallback_res.text, view_url
            else:
                raise Exception(f"Final fetch failed. Only {len(fallback_res.text)} chars retrieved.")

        except Exception as e:
            # במקרה של שגיאה, מחזירים הודעה ברורה
            raise Exception(f"Wayback Manual Construction Error: {str(e)}")