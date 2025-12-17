import requests
import time
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException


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


# --- אסטרטגיה 2: גלישה מלאה (Selenium) - הגרסה המתוקנת והנוקשה ---
class SeleniumStrategy(IScraperStrategy):
    def __init__(self, driver: webdriver, scroll_timeout: int = 10, scroll_limit: int = 3):
        self.driver = driver
        self.total_timeout = scroll_timeout  # זה הזמן הכולל להכל (טעינה + גלילה)
        self.scroll_limit = scroll_limit  # מקסימום פעמים לגלול פיזית

    def fetch(self, url: str) -> tuple[str, str]:
        print(f"🕵️‍♂️ [Selenium] Starting fetch for {url} (Total Budget: {self.total_timeout}s)...")

        # 1. התחלת שעון עצר גלובלי (תקציב זמן כולל)
        start_time = time.time()

        # הגדרת Timeout לדרייבר (למקרה שהדף נתקע בטעינה ראשונית)
        self.driver.set_page_load_timeout(self.total_timeout)
        self.driver.set_script_timeout(self.total_timeout)

        try:
            self.driver.get(url)
        except TimeoutException:
            print("🛑 Page load timed out (Hard Stop)! forcing window.stop()...")
            try:
                self.driver.execute_script("window.stop();")
            except:
                pass

        # 2. חישוב כמה זמן נשאר לגלילה מתוך התקציב המקורי
        elapsed = time.time() - start_time
        remaining_time = self.total_timeout - elapsed

        if remaining_time <= 1:
            print("⏳ No time left for scrolling. Returning what we have.")
            return self.driver.page_source, self.driver.current_url

        print(f"⏳ Page loaded in {int(elapsed)}s. Remaining budget for scroll: {int(remaining_time)}s")

        # 3. לולאת גלילה קשיחה
        # התנאי: גם לא עברנו את מספר הגלילות וגם נשאר זמן בתקציב הכללי
        for i in range(self.scroll_limit):
            # בדיקה קריטית לפני כל גלילה: האם חרגנו מהזמן הכולל?
            if (time.time() - start_time) > self.total_timeout:
                print("🛑 Total timeout reached during scroll loop! Stopping.")
                break

            try:
                print(f"📜 Scroll {i + 1}/{self.scroll_limit}...")
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

                # המתנה קצרה לטעינת תוכן, אבל כזו שלא תגרום לחריגה
                time.sleep(1.5)
            except Exception as e:
                print(f"⚠️ Scroll error: {e}")
                break

        print("✅ Fetch complete.")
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

            # 2. ניסיון סלניום (עם הגבלת זמן גם כאן - הוספתי את הלוגיקה החדשה גם פה)
            if self.driver:
                print(f"🕵️‍♂️ [Attempt 1] Selenium with Optimized URL...")

                # שימוש בטיימר גלובלי גם פה
                global_timeout = 20
                start_time = time.time()
                self.driver.set_page_load_timeout(global_timeout)

                try:
                    self.driver.get(raw_url)
                    # המתנה פסיבית קצרה
                    time.sleep(3)
                except TimeoutException:
                    print("🛑 Archive load timed out! Stopping...")
                    try:
                        self.driver.execute_script("window.stop();")
                    except:
                        pass

                # בדיקה מהירה אם יש תוכן
                try:
                    visible_text = self.driver.find_element(By.TAG_NAME, "body").text
                    print(f"📊 Quality Check: {len(visible_text)} chars visible.")
                    if len(visible_text) > 500:
                        return self.driver.page_source, original_snapshot
                except:
                    pass

                print(f"⚠️ Warning: Selenium page seems empty. Switching to Rescue Mode...")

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