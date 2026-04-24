import google.generativeai as genai
import json
import time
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

    def _call_api_with_retry(self, prompt: str, retries: int = 3):
        """Protected request sending with cooldown to prevent blocking"""
        for attempt in range(retries):
            try:
                response = self.model.generate_content(prompt)
                # 15 second cooldown between comparison analyses
                print("✅ Analyst comparison complete. Cooling down for 15s...")
                time.sleep(15)
                return response
            except Exception as e:
                error_msg = str(e)
                if "429" in error_msg or "Quota" in error_msg:
                    print(f"⚠️ Analyst Quota Hit. Waiting 60s...")
                    time.sleep(60)
                    continue
                raise e
        raise Exception("Analyst failed due to Quota limits")

    def analyze(self, old_text: str, new_text: str, context_label: str = "Standard Update Check") -> AnalysisResult:
        try:
            # Build prompt using PromptManager
            user_msg = PromptManager.build_user_message(old_text, new_text, context_label)
            full_prompt = f"{PromptManager.SYSTEM_PROMPT}\n\n{user_msg}"

            response = self._call_api_with_retry(full_prompt)
            clean_text = response.text.replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_text)

            return AnalysisResult(
                score=data.get("score", 0),
                confidence_score=data.get("confidence_score", 0),
                bottom_line=data.get("bottom_line", "No summary available"),
                executive_summary=data.get("executive_summary", "No summary")
            )
        except Exception as e:
            print(f"Gemini Analyst Error: {e}")
            return AnalysisResult(0, 0, "Analysis error", str(e))
