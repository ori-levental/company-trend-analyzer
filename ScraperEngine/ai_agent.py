import google.generativeai as genai
import os
import json
from dotenv import load_dotenv


# הגדרת ה-API KEY (מומלץ לשים ב-.env, כאן זה לפשטות)
# os.environ["GOOGLE_API_KEY"] = "YOUR_GEMINI_API_KEY"
genai.configure(api_key="AIzaSyCCb-PKwgidl2BA1L95-NdXNt5yHDzWjuY")


class AIAgent:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-pro')

    def analyze_page(self, page_text: str, links: list, user_goal: str):
        """
        שולח ל-AI את הטקסט + הלינקים ומבקש החלטה
        """
        # בניית הפרומפט המעודכן שכולל את הלינקים
        prompt = f"""
        You are an AI Web Crawler Agent.

        **USER GOAL:** "{user_goal}"

        **CURRENT PAGE CONTENT (Summary):**
        {page_text[:8000]} 

        **AVAILABLE LINKS:**
        {links[:50]}

        **TASK:**
        1. Extract any information relevant to the user goal.
        2. Decide if we have enough information to satisfy the goal.
        3. If NOT, choose the best link from the list to visit next.

        **OUTPUT FORMAT (JSON ONLY):**
        {{
            "extracted_data": {{ "key": "value" }},
            "is_goal_complete": true/false,
            "next_url_to_visit": "URL_FROM_LIST" (or null if complete or no good link)
        }}
        """

        try:
            response = self.model.generate_content(prompt)
            clean_json = response.text.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_json)
        except Exception as e:
            print(f"⚠️ AI Analysis Error: {e}")
            return None