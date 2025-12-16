from .base_analyzer import BaseAnalyzer
from .gemini_service import GeminiAnalyzer
from .openai_service import OpenAIAnalyzer


class AnalyzerFactory:
    @staticmethod
    def create_analyzer(provider: str, api_key: str) -> BaseAnalyzer:
        """
        Factory method to instantiate the correct analyzer.
        """
        if provider.lower() == "openai":
            return OpenAIAnalyzer(api_key)

        elif provider.lower() == "gemini":
            return GeminiAnalyzer(api_key)

        # Future: Add "claude" or "local" here
        raise ValueError(f"Unknown provider type: {provider}")