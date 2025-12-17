import google.generativeai as genai
import json
import time
from .base_analyzer import BaseAnalyzer
from .models import AnalysisResult
from .prompts import PromptManager


class GeminiAnalyzer(BaseAnalyzer):
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        # שימוש במודל היציב והמהיר
        self.model = genai.GenerativeModel(
            'gemini-flash-latest',
            generation_config={"response_mime_type": "application/json"}
        )

    def _call_api_with_retry(self, prompt: str, retries: int = 3):
        """
        שולח בקשה לגוגל עם מנגנון ניסיון חוזר (Retry) במקרה של עומס (429).
        """
        for attempt in range(retries):
            try:
                return self.model.generate_content(prompt)
            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg or "Quota" in error_msg:
                    print(f"\n⚠️ עומס בגוגל (429). מחכה 60 שניות (ניסיון {attempt + 1}/{retries})...")
                    time.sleep(60)
                    continue
                else:
                    raise e
        raise Exception("Failed after max retries due to Quota limits")

    def analyze(self, old_text: str, new_text: str, context_label: str = "Standard Update Check") -> AnalysisResult:
        try:
            user_msg = PromptManager.build_user_message(old_text, new_text, context_label)
            full_prompt = f"{PromptManager.SYSTEM_PROMPT}\n\n{user_msg}"

            # 1. שליחה עם הגנה מפני קריסות
            response = self._call_api_with_retry(full_prompt)

            # 2. ניקוי הטקסט מתגיות קוד (לפעמים גוגל מחזיר ```json בהתחלה)
            clean_text = response.text.replace("```json", "").replace("```", "").strip()

            # 3. המרה ל-JSON
            data = json.loads(clean_text)

            # 4. החזרת האובייקט החדש והרזה
            return AnalysisResult(
                score=data.get("score", 0),
                confidence_score=data.get("confidence_score", 0),
                bottom_line=data.get("bottom_line", "לא התקבל סיכום"),
                executive_summary=data.get("executive_summary", "No summary")
            )

        except Exception as e:
            print(f"Gemini Analyze Error: {e}")
            # במקרה של שגיאה קריטית, מחזירים אובייקט ריק עם הודעת שגיאה
            return AnalysisResult(0, 0, "שגיאת מערכת בניתוח", str(e))

    def analyze_trends(self, history_events: list) -> dict:
        try:
            user_msg = PromptManager.build_trend_message(history_events)
            full_prompt = f"{PromptManager.SYSTEM_PROMPT}\n\n{user_msg}"  # שים לב: כאן אולי תרצה בעתיד פרומפט נפרד לטרנדים
            response = self._call_api_with_retry(full_prompt)
            return json.loads(response.text)
        except Exception as e:
            print(f"Gemini Trend Error: {e}")
            return {"error": str(e)}