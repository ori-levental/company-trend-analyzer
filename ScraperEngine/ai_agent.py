import google.generativeai as genai
import os
import json
import time
import re
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())


class AIAgent:
    def __init__(self):
        # 1. טעינת מפתח
        api_key = os.getenv("GEMINI_API_KEY")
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

    def _clean_and_parse_json(self, raw_text):
        """פונקציה מרכזית אחת לניקוי JSON"""
        try:
            clean_text = re.sub(r'```json\s*|```\s*', '', raw_text)
            start = clean_text.find('{')
            end = clean_text.rfind('}') + 1
            if start != -1 and end != 0:
                return json.loads(clean_text[start:end])
            return json.loads(clean_text)
        except Exception as e:
            print(f"❌ JSON Parse Error: {e}")
            return None

    def ask(self, prompt):
        try:
            response = self.model.generate_content(prompt)
            text = response.text

            # ניקוי אגרסיבי יותר
            # 1. הסרת תגיות Markdown
            text = re.sub(r'```[a-zA-Z]*', '', text).replace('```', '')

            # 2. חילוץ מה שבין הסוגריים המסולסלים הראשונים והאחרונים
            start = text.find('{')
            end = text.rfind('}') + 1

            if start != -1 and end != 0:
                json_str = text[start:end]
                return json.loads(json_str)

            return json.loads(text)  # ניסיון אחרון אם אין סוגריים

        except Exception as e:
            print(f"⚠️ AI Synthesis Error: {e}")
            # במקרה של כשל, נחזיר דיקט עם השגיאה כדי שה-Researcher לא יקרוס
            return None

