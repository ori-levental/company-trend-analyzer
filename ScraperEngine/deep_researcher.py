import time
import json


# שים לב: מחקנו את import re כי אנחנו לא עושים regex פה יותר

class DeepResearcher:
    def __init__(self, scraper, ai_agent, data_manager):
        self.scraper = scraper
        self.ai_agent = ai_agent
        self.data_manager = data_manager

        self.keywords = [
            'about', 'team', 'founders', 'who-we-are', 'our-story',
            'partners', 'impact', 'economy', 'financial', 'annual-report',
            'model', 'solution', 'how-it-works', 'pricing', 'product',
            'contact', 'press', 'news'
        ]

    # --- מחקנו את _extract_json מכאן! זה לא התפקיד של החוקר ---

    def run_research(self, target_url, company_name="Unknown", max_sub_pages=3):
        print(f"🕵️‍♂️ Starting deep research on: {target_url}")

        # 1. סריקת דף הבית
        home_res = self.scraper.scrape_url(target_url, force_dynamic=True)
        if not home_res.success:
            return {"error": "Failed to scrape homepage", "details": home_res.clean_text}

        # 2. סינון לינקים חכם
        discovered_links = []
        for link in home_res.links:
            full_url = link if link.startswith('http') else target_url.rstrip('/') + '/' + link.lstrip('/')
            if target_url in full_url and full_url != target_url:
                if any(word in full_url.lower() for word in self.keywords):
                    if full_url not in discovered_links:
                        discovered_links.append(full_url)

        # 3. איסוף תוכן
        target_queue = discovered_links[:max_sub_pages]
        print(f"📍 Selected {len(target_queue)} high-value sub-pages: {target_queue}")

        cumulative_text = f"SOURCE: {target_url}\n{home_res.clean_text[:8000]}\n"
        for url in target_queue:
            print(f"📖 Scraping: {url}")
            res = self.scraper.scrape_url(url, force_dynamic=True)
            if res.success:
                cumulative_text += f"\nSOURCE: {url}\n{res.clean_text[:7000]}\n"
            time.sleep(2)

        # 4. ניתוח AI סופי - השינוי הגדול כאן
        print("🧠 Synthesizing final data with AI...")
        prompt = self._build_prompt(cumulative_text)

        # --- שינוי: שימוש ב-Agent במקום עבודה שחורה ---
        # ה-Researcher מבקש מהסוכן: "קח את הפרומפט ותחזיר לי JSON"
        final_data = self.ai_agent.ask(prompt)

        if final_data:
            # שמירה
            self.data_manager.save_snapshot(
                company_name=company_name,
                clean_text=json.dumps(final_data, indent=4, ensure_ascii=False),
                source_url=target_url,
                tag="deep_research"
            )
            # העלאה ל-Database (אם קיים המנגנון)
            if hasattr(self.data_manager, 'upload_company_json'):
                self.data_manager.upload_company_json("companies", company_name, target_url, final_data)

            return final_data

        else:
            return {"error": "AI failed to return valid JSON"}

    def _build_prompt(self, text):
        return f"""
        Analyze the collected text and extract structured data.
        TEXT: {text[:30000]}

        OUTPUT JSON ONLY:
        {{
            "founders": "Names...",
            "economic_value": "Funding/Revenue...",
            "team_size": "Number...",
            "business_model": "SaaS/NGO/etc..."
        }}
        """