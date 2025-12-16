# gemini_service.py
import google.generativeai as genai
import json
from .base_analyzer import BaseAnalyzer
from .models import AnalysisResult
from .prompts import PromptManager


class GeminiAnalyzer(BaseAnalyzer):
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(
            'gemini-flash-latest',
            generation_config={"response_mime_type": "application/json"}
        )

    # הוספנו פרמטר אופציונלי context_label
    def analyze(self, old_text: str, new_text: str, context_label: str = "Standard Update Check") -> AnalysisResult:
        try:
            # 1. בניית הפרומפט עם ההקשר (תקופה ארוכה/קצרה)
            user_msg = PromptManager.build_user_message(old_text, new_text, context_label)
            full_prompt = f"{PromptManager.SYSTEM_PROMPT}\n\n{user_msg}"

            # 2. שליחה ל-AI
            response = self.model.generate_content(full_prompt)

            # 3. פענוח
            data = json.loads(response.text)

            # 4. החזרת התוצאה עם השדות החדשים
            return AnalysisResult(
                score=data.get("score", 0),
                category=data.get("category", "Unknown"),
                bottom_line=data.get("bottom_line", "לא התקבל סיכום"),  # <<< השדה החדש
                executive_summary=data.get("executive_summary", "No summary"),
                sentiment=data.get("sentiment", "Neutral"),
                evidence=data.get("evidence", [])
            )

        except Exception as e:
            print(f"Gemini Error: {e}")
            # במקרה שגיאה נחזיר אובייקט ריק
            return AnalysisResult(0, "Error", "Error", str(e), "Error")