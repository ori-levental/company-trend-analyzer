import time
import json
from urllib.parse import urlparse

from rich.console import Console
from rich.layout import Layout
from rich.panel import Panel
from rich.live import Live
from rich.table import Table
from rich import box


class DeepResearcher:
    def __init__(self, scraper, ai_agent, data_manager):
        self.scraper = scraper
        self.ai_agent = ai_agent
        self.data_manager = data_manager

        # מילות מפתח מורחבות הכוללות חיפוש פנימי וחיצוני
        self.keywords = [
            'about', 'team', 'founders', 'who-we-are', 'our-story',
            'partners', 'impact', 'economy', 'financial', 'annual-report',
            'model', 'solution', 'how-it-works', 'pricing', 'product',
            'contact', 'press', 'news', 'interview', 'article', 'funding',
            'linkedin', 'crunchbase', 'techcrunch'
        ]

        # רשימת דומיינים מורשים ליציאה חיצונית לצורך העשרת הניתוח
        self.external_whitelist = [
            'linkedin.com', 'crunchbase.com', 'techcrunch.com',
            'forbes.com', 'reuters.com', 'bloomberg.com', 'calcalist.co.il'
        ]

    def run_research(self, target_url, company_name="Unknown", max_sub_pages=4):
        print(f"🕵️‍♂️ Starting deep research on: {target_url}")

        # חילוץ דומיין בסיס למניעת יציאה לאתרים לא רצויים
        base_domain = urlparse(target_url).netloc.replace('www.', '')

        # 1. סריקת דף הבית (תמיד בדינמי כדי לחלץ לינקים בצורה מלאה)
        home_res = self.scraper.scrape_url(target_url, force_dynamic=True)
        if not home_res.success:
            return {"error": "Failed to scrape homepage", "details": home_res.error_message}

        # 2. סינון לינקים חכם (פנימיים + חיצוניים מורשים)
        discovered_links = []
        for link in home_res.links:
            parsed_link = urlparse(link)
            link_domain = parsed_link.netloc.replace('www.', '')

            is_internal = base_domain in link_domain
            is_trusted_external = any(trusted in link_domain for trusted in self.external_whitelist)

            if (is_internal or is_trusted_external) and link != target_url:
                if any(word in link.lower() for word in self.keywords):
                    if link not in discovered_links:
                        discovered_links.append(link)

        # 3. איסוף תוכן מצטבר
        target_queue = discovered_links[:max_sub_pages]
        print(f"📍 Selected {len(target_queue)} high-value targets: {target_queue}")

        cumulative_text = f"SOURCE: {target_url}\n{home_res.clean_text[:8000]}\n"

        for url in target_queue:
            print(f"📖 Scraping: {url}")

            # בדיקה אם הדף חיצוני - אם כן, נשתמש בסלניום לעקיפת חסימות
            is_ext = base_domain not in urlparse(url).netloc
            res = self.scraper.scrape_url(url, force_dynamic=is_ext)

            if res.success:
                cumulative_text += f"\nSOURCE: {url}\n{res.clean_text[:7000]}\n"
            time.sleep(2)  # מניעת חסימת IP

        # 4. ניתוח AI סופי באמצעות ה-Agent
        print("🧠 Synthesizing final data with AI...")
        prompt = self._build_prompt(cumulative_text)

        # שימוש ב-AIAgent לחילוץ JSON נקי
        final_data = self.ai_agent.ask(prompt)

        if final_data:
            # שמירה מקומית (ללא שינוי לוגיקת האחסון שלך)
            self.data_manager.save_snapshot(
                company_name=company_name,
                clean_text=json.dumps(final_data, indent=4, ensure_ascii=False),
                source_url=target_url,
                tag="deep_research"
            )
            return final_data
        else:
            return {"error": "AI failed to return valid JSON"}

    def _build_prompt(self, text):
        return f"""
        Analyze the following company data and provide a strategic summary.
        Return ONLY a valid JSON object. Do not include any markdown formatting like ```json.

        TEXT:
        {text[:30000]}

        REQUIRED JSON FORMAT:
        {{
            "founders": "names",
            "economic_value": "funding/revenue",
            "team_size": "estimated number",
            "business_model": "monetization and core products",
            "strategic_pivot": "detected shifts in strategy",
            "market_perception": "how the market views them"
        }}
        """