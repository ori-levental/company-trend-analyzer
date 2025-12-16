import google.generativeai as genai
import json
from .base_analyzer import BaseAnalyzer
from .models import AnalysisResult
from .prompts import PromptManager


class GeminiAnalyzer(BaseAnalyzer):
    def __init__(self, api_key: str):
        # 1. הגדרת המפתח של גוגל
        genai.configure(api_key=api_key)

        # 2. הגדרת המודל והוראה להחזיר JSON בלבד
        self.model = genai.GenerativeModel(
            'gemini-1.5-flash',
            generation_config={"response_mime_type": "application/json"}
        )

    def analyze(self, old_text: str, new_text: str) -> AnalysisResult:
        try:
            # הכנת הטקסט
            user_msg = PromptManager.build_user_message(old_text, new_text)

            # בג'מיני הכי נוח לחבר את ה-System Prompt וה-User Prompt ביחד
            full_prompt = f"{PromptManager.SYSTEM_PROMPT}\n\n{user_msg}"

            # שליחה לגוגל
            response = self.model.generate_content(full_prompt)

            # פענוח התשובה (מגיעה כטקסט JSON)
            data = json.loads(response.text)

            # המרה לאובייקט שלנו
            return AnalysisResult(
                score=data.get("score", 0),
                category=data.get("category", "Unknown"),
                executive_summary=data.get("executive_summary", "No summary"),
                sentiment=data.get("sentiment", "Neutral"),
                evidence=data.get("evidence", [])
            )

        except Exception as e:
            print(f"Gemini Error: {e}")
            return AnalysisResult(0, "Error", str(e), "Error")