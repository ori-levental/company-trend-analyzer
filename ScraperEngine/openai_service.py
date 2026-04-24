import json
from openai import OpenAI
from .base_analyzer import BaseAnalyzer
from .models import AnalysisResult
from .prompts import PromptManager

class OpenAIAnalyzer(BaseAnalyzer):
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)

    def analyze(self, old_text: str, new_text: str, context_label: str = "Standard Update Check") -> AnalysisResult:
        try:
            user_content = PromptManager.build_user_message(old_text, new_text, context_label)

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": PromptManager.SYSTEM_PROMPT},
                    {"role": "user", "content": user_content}
                ],
                temperature=0,
                response_format={"type": "json_object"}
            )

            json_content = response.choices[0].message.content
            data = json.loads(json_content)

            return AnalysisResult(
                score=data.get("score", 0),
                confidence_score=data.get("confidence_score", 0),
                bottom_line=data.get("bottom_line", "No summary available"),
                executive_summary=data.get("executive_summary", "No summary")
            )

        except Exception as e:
            print(f"OpenAI Error: {e}")
            return AnalysisResult(0, 0, "Error", str(e))
