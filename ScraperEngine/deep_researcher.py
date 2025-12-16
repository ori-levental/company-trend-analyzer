import time
import json
import re


class DeepResearcher:
    def __init__(self, scraper, ai_agent, data_manager):
        self.scraper = scraper
        self.ai_agent = ai_agent
        self.data_manager = data_manager

        # הרחבת מילות המפתח לסינון לינקים חכם
        self.keywords = [
            'about', 'team', 'founders', 'who-we-are', 'our-story',  # צוות ומקימים
            'partners', 'impact', 'economy', 'financial', 'annual-report',  # כלכלה ואימפקט
            'model', 'solution', 'how-it-works', 'pricing', 'product',  # מודל עסקי
            'contact', 'press', 'news'  # מידע כללי תומך
        ]

    def _extract_json(self, text):
        try:
            match = re.search(r'(\{.*\})', text, re.DOTALL)
            return match.group(1) if match else text
        except:
            return text

    def run_research(self, target_url, company_name="Unknown", max_sub_pages=3):
        print(f"🕵️‍♂️ Starting deep research on: {target_url}")

        # 1. סריקת דף הבית
        home_res = self.scraper.scrape_url(target_url, force_dynamic=True)
        if not home_res.success:
            return {"error": "Failed to scrape homepage"}

        # 2. סינון לינקים חכם (Logic Layer)
        discovered_links = []
        for link in home_res.links:
            # נרמול לינק (הופך /about ל- https://site.com/about)
            full_url = link if link.startswith('http') else target_url.rstrip('/') + '/' + link.lstrip('/')

            # בדיקה אם הלינק פנימי ורלוונטי
            if target_url in full_url and full_url != target_url:
                if any(word in full_url.lower() for word in self.keywords):
                    if full_url not in discovered_links:
                        discovered_links.append(full_url)

        # 3. איסוף תוכן מהשכבות שנבחרו
        target_queue = discovered_links[:max_sub_pages]
        print(f"📍 Selected {len(target_queue)} high-value sub-pages: {target_queue}")

        cumulative_text = f"SOURCE: {target_url}\n{home_res.clean_text[:8000]}\n"
        for url in target_queue:
            print(f"📖 Scraping: {url}")
            res = self.scraper.scrape_url(url, force_dynamic=True)
            if res.success:
                cumulative_text += f"\nSOURCE: {url}\n{res.clean_text[:7000]}\n"
            time.sleep(2)

        # 4. ניתוח AI סופי
        print("🧠 Synthesizing final data with AI...")
        prompt = self._build_prompt(cumulative_text)

        try:
            # הגנה על Quota
            time.sleep(10)
            response = self.ai_agent.model.generate_content(prompt)
            final_data = json.loads(self._extract_json(response.text))

            # שמירה מסודרת
            self.data_manager.save_snapshot(company_name, json.dumps(final_data, indent=4), target_url, "deep_research")
            return final_data
        except Exception as e:
            return {"error": str(e)}

    def _build_prompt(self, text):
        return f"""
        Analyze the collected text and extract:
        1. Founders: Names and background.
        2. Economic Value: Scale, funding, or impact.
        3. Team: Size and key members.
        4. Business Model: How they operate and generate value.

        TEXT: {text[:28000]}
        OUTPUT JSON ONLY:
        {{"founders": "", "economic_value": "", "team_size": "", "business_model": ""}}
        """