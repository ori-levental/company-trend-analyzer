import google.generativeai as genai
import json
import time
from .base_analyzer import BaseAnalyzer
from .models import AnalysisResult
from .prompts import PromptManager


class GeminiAnalyzer(BaseAnalyzer):
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        # Using the existing model (pointing to latest, likely 2.5-flash)
        self.model = genai.GenerativeModel(
            'gemini-flash-latest',
            generation_config={"response_mime_type": "application/json"}
        )

    def _call_api_with_retry(self, prompt: str, retries: int = 3):
        """
        Sends request to Google with retry mechanism and aggressive rate limiting.
        """
        for attempt in range(retries):
            try:
                # 1. Send request to AI
                response = self.model.generate_content(prompt)

                # 2. Rate limit protection mechanism
                # Since limit is 5 requests per minute, wait 15 seconds after each success.
                # This ensures max 4 requests per minute.
                print("✅ AI request successful. Cooling down for 15s to respect quota...")
                time.sleep(13)

                return response

            except Exception as e:
                error_msg = str(e)
                # Detect overload errors
                if "429" in error_msg or "Quota" in error_msg:
                    wait_time = 60  # Longer wait for quota exceeded
                    print(f"\n⚠️ Google API overloaded (429). Waiting {wait_time} seconds (attempt {attempt + 1}/{retries})...")
                    time.sleep(wait_time)
                    continue
                else:
                    # Other errors (like format) are thrown immediately
                    raise e

        raise Exception("Failed after max retries due to Quota limits")

    def analyze(self, old_text: str, new_text: str, context_label: str = "Standard Update Check") -> AnalysisResult:
        try:
            user_msg = PromptManager.build_user_message(old_text, new_text, context_label)
            full_prompt = f"{PromptManager.SYSTEM_PROMPT}\n\n{user_msg}"

            # Send through protected function
            response = self._call_api_with_retry(full_prompt)

            # Clean text from code tags
            clean_text = response.text.replace("```json", "").replace("```", "").strip()

            # Convert to JSON
            data = json.loads(clean_text)

            return AnalysisResult(
                score=data.get("score", 0),
                confidence_score=data.get("confidence_score", 0),
                bottom_line=data.get("bottom_line", "No summary available"),
                executive_summary=data.get("executive_summary", "No summary")
            )

        except Exception as e:
            print(f"Gemini Analyze Error: {e}")
            return AnalysisResult(0, 0, "Analysis error", str(e))

    def analyze_trends(self, history_events: list) -> dict:
        try:
            user_msg = PromptManager.build_trend_message(history_events)
            full_prompt = f"{PromptManager.SYSTEM_PROMPT}\n\n{user_msg}"

            # Also use protected function here
            response = self._call_api_with_retry(full_prompt)
            return json.loads(response.text)
        except Exception as e:
            print(f"Gemini Trend Error: {e}")
            return {"error": str(e)}
