import google.generativeai as genai
import os
import json
import time
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())


class AIAgent:
    def __init__(self):
        # 1. טעינת מפתח
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            print("❌ Error: API Key is missing.")
            return

        genai.configure(api_key=api_key)

        # 2. בחירה דינמית של המודל (הפתרון ל-404)
        # אנחנו לא מנחשים שם, אנחנו בוחרים מתוך מה שקיים בפועל אצלך
        self.model_name = self._get_valid_model_name()

        print(f"🤖 AI Agent Successfully Connected to: {self.model_name}")
        self.model = genai.GenerativeModel(self.model_name)

    def _get_valid_model_name(self):
        """פונקציה ששואלת את גוגל איזה מודלים פתוחים ובוחרת אחד שעובד"""
        try:
            print("🔍 Asking Google for available models...")
            available_models = []
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    available_models.append(m.name)

            if not available_models:
                raise ValueError("No models found! Check API Key.")

            # סדר עדיפויות חכם:
            # 1. נחפש את Flash 1.5 (הכי טוב)
            for m in available_models:
                if "gemini-1.5-flash" in m and "latest" not in m: return m

            # 2. נחפש כל Flash אחר
            for m in available_models:
                if "flash" in m: return m

            # 3. אם אין ברירה, ניקח Pro
            for m in available_models:
                if "gemini-1.5-pro" in m: return m

            # 4. המוצא האחרון - הראשון ברשימה
            return available_models[0]

        except Exception as e:
            print(f"⚠️ Error listing models: {e}")
            # ברירת מחדל למקרה קיצון
            return "models/gemini-1.5-flash"

    def analyze_page(self, page_text: str, links: list, user_goal: str):
        # האטה יזומה כדי למנוע Rate Limit
        print("⏳ Pause for 5 seconds to prevent Google Rate Limit...")
        time.sleep(5)

        prompt = f"""
        You are an AI Web Crawler.
        GOAL: "{user_goal}"
        CONTENT Summary: {page_text[:15000]} 
        LINKS: {links[:50]}

        TASK:
        1. Extract data.
        2. Is goal done?
        3. Next link?

        OUTPUT JSON ONLY:
        {{
            "extracted_data": {{ "key": "value" }},
            "is_goal_complete": true/false,
            "next_url_to_visit": "URL" (or null)
        }}
        """

        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(prompt)
                clean_json = response.text.replace("```json", "").replace("```", "").strip()
                return json.loads(clean_json)

            except Exception as e:
                error_msg = str(e).lower()

                if "429" in error_msg or "quota" in error_msg:
                    wait_time = 15 * (attempt + 1)
                    print(f"⚠️ Rate Limit Hit. Sleeping {wait_time}s... ({attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                elif "404" in error_msg:
                    print(f"❌ Error 404: The model {self.model_name} suddenly failed.")
                    return None
                else:
                    print(f"⚠️ AI Error: {e}")
                    time.sleep(2)

        return None