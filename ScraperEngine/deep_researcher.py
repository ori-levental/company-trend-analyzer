import time
import json
import random
from urllib.parse import urlparse


class DeepResearcher:
    def __init__(self, scraper, ai_agent, data_manager):
        self.scraper = scraper
        self.ai_agent = ai_agent
        self.data_manager = data_manager

        # --- שיפור 1: הרחבת מילות המפתח בצורה משמעותית ---
        self.keywords = [
            # כללי ועסקי
            'about', 'team', 'founders', 'who-we-are', 'our-story', 'management', 'board',
            'partners', 'investors', 'relations', 'careers', 'jobs',
            # מוצר וטכנולוגיה
            'product', 'solution', 'technology', 'how-it-works', 'platform', 'features',
            'pricing', 'plans', 'demo', 'docs', 'whitepaper', 'case-studies',
            # פיננסי וחדשות
            'impact', 'economy', 'financial', 'annual-report', 'esg',
            'press', 'news', 'blog', 'media', 'funding',
            # חיצוניים
            'linkedin', 'crunchbase', 'techcrunch', 'wikipedia'
        ]

        self.external_whitelist = [
            'linkedin.com', 'crunchbase.com', 'techcrunch.com',
            'forbes.com', 'reuters.com', 'bloomberg.com', 'calcalist.co.il',
            'globes.co.il', 'themarker.com'
        ]

    # --- שיפור 2: ברירת מחדל של 10 דפים ---
    def run_research(self, target_url, company_name="Unknown", max_sub_pages=10):
        print(f"🕵️‍♂️ Starting deep research on: {target_url} (Targeting {max_sub_pages} pages)")

        base_domain = urlparse(target_url).netloc.replace('www.', '')

        # 1. סריקת דף הבית
        home_res = self.scraper.scrape_url(target_url, force_dynamic=True , timeout=40)
        if not home_res.success:
            return {"error": "Failed to scrape homepage", "details": home_res.error_message}

        # 2. סינון ומיון לינקים (Logic Upgrade)
        all_internal_links = []
        high_value_links = []

        for link in home_res.links:
            parsed = urlparse(link)
            domain = parsed.netloc.replace('www.', '')

            # סינון זבל (Login, Signup, Privacy וכו')
            if any(x in link.lower() for x in ['login', 'signup', 'signin', 'privacy', 'terms', 'forgot-password']):
                continue

            # בדיקה אם זה פנימי או חיצוני מורשה
            is_internal = base_domain in domain
            is_trusted = any(ext in domain for ext in self.external_whitelist)

            if (is_internal or is_trusted) and link != target_url:
                # אם זה לינק "זהב" (מכיל מילת מפתח)
                if any(word in link.lower() for word in self.keywords):
                    if link not in high_value_links:
                        high_value_links.append(link)
                # אם זה סתם לינק פנימי
                elif is_internal:
                    if link not in all_internal_links:
                        all_internal_links.append(link)

        # --- שיפור 3: מנגנון השלמה (Backfill) ---
        # קודם לוקחים את כל הלינקים החשובים
        target_queue = high_value_links[:max_sub_pages]

        # אם חסר לנו כדי להגיע למכסה (למשל מצאנו רק 4 חשובים, ורוצים 10)
        # נמלא את השאר מלינקים פנימיים רגילים
        if len(target_queue) < max_sub_pages:
            remaining_slots = max_sub_pages - len(target_queue)
            # לוקחים אקראית כדי לגוון, או את הראשונים
            fillers = all_internal_links[:remaining_slots]
            target_queue.extend(fillers)

        print(
            f"📍 Final Queue: {len(target_queue)} URLs (Priority: {len(high_value_links)}, Fillers: {len(target_queue) - len(high_value_links)})")

        # 3. איסוף תוכן
        cumulative_text = f"SOURCE: {target_url}\n{home_res.clean_text[:6000]}\n"

        for i, url in enumerate(target_queue):
            print(f"📖 [{i + 1}/{len(target_queue)}] Scraping: {url}")

            is_ext = base_domain not in urlparse(url).netloc

            # סריקה עם הגנות ה-Selenium החדשות שלך
            res = self.scraper.scrape_url(url, force_dynamic=is_ext , timeout=40)

            if res.success:
                # הוספת התוכן למאגר
                cumulative_text += f"\n--- SOURCE: {url} ---\n{res.clean_text[:5000]}\n"

            # המתנה קצרה יותר (1 שניה) כדי לרוץ מהר, הוספנו הגנות בסקרייפר עצמו
            time.sleep(1)

            # 4. הכנה ל-AI
        print("🧠 Synthesizing final data with AI...")

        # --- שיפור 4: הגדלת החלון ל-AI ---
        # עכשיו שיש לנו הרבה דפים, נשלח עד 50,000 תווים (תלוי במודל שלך, ל-GPT4/Claude זה כלום)
        final_prompt_text = cumulative_text[:50000]

        prompt = self._build_prompt(final_prompt_text)

        try:
            start_ai = time.time()
            final_data = self.ai_agent.ask(prompt)
            print(f"✅ AI Analysis complete in {time.time() - start_ai:.1f}s")

            if final_data:
                self.data_manager.save_snapshot(
                    company_name=company_name,
                    clean_text=json.dumps(final_data, indent=4, ensure_ascii=False),
                    source_url=target_url,
                    tag="deep_research_v2"
                )
                return final_data
            else:
                return {"error": "AI failed to return valid JSON"}
        except Exception as e:
            print(f"❌ AI Error: {e}")
            return {"error": str(e)}

    def _build_prompt(self, text):
        return f"""
        You are a senior investment analyst. 
        Analyze the provided scraped text from multiple pages of a company's digital footprint.

        Ignore navigation, footers, cookies, and duplicate generic text.
        Focus on extracting specific, non-obvious details.

        TEXT DATA:
        {text}

        ---------------------
        INSTRUCTIONS:
        Return ONLY a valid JSON object. 
        Do not use markdown blocks.

        REQUIRED JSON FORMAT:
        {{
            "founders": "names and background if available",
            "economic_value": "funding rounds, investors, revenue clues",
            "team_size": "estimated count based on linkedin/about pages",
            "business_model": "B2B/B2C, pricing model, core value prop",
            "strategic_focus": "current main goals or pivots",
            "market_perception": "press sentiment or awards",
            "key_partners": "list of partners or clients mentioned"
        }}
        """