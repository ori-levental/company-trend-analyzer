import json
from openai import OpenAI
from .base_analyzer import BaseAnalyzer
from .models import AnalysisResult
from .prompts import PromptManager

class OpenAIAnalyzer(BaseAnalyzer):
    def __init__(self, api_key: str):
        # Initialize the OpenAI client (C# equivalent: HttpClient setup)
        self.client = OpenAI(api_key=api_key)

    def analyze(self, old_text: str, new_text: str) -> AnalysisResult:
        try:
            # 1. Prepare the prompt
            user_content = PromptManager.build_user_message(old_text, new_text)

            # 2. Call the API
            response = self.client.chat.completions.create(
                model="gpt-4o",  # Or "gpt-3.5-turbo" to save money
                messages=[
                    {"role": "system", "content": PromptManager.SYSTEM_PROMPT},
                    {"role": "user", "content": user_content}
                ],
                temperature=0,  # Strict / Deterministic
                response_format={"type": "json_object"}  # Force valid JSON
            )

            # 3. Parse the result (Deserialize JSON)
            json_content = response.choices[0].message.content
            data = json.loads(json_content)

            # 4. Map to our DTO object
            return AnalysisResult(
                score=data.get("score", 0),
                category=data.get("category", "Unknown"),
                executive_summary=data.get("executive_summary", "No summary provided"),
                sentiment=data.get("sentiment", "Neutral"),
                evidence=data.get("evidence", [])
            )

        except Exception as e:
            # Error handling (simulated logging)
            print(f"Error during AI analysis: {e}")
            # Return an empty/error result instead of crashing
            return AnalysisResult(0, "Error", str(e), "Error")