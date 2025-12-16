# base_analyzer.py
from abc import ABC, abstractmethod
from .models import AnalysisResult

class BaseAnalyzer(ABC):
    @abstractmethod
    # הוספנו את context_label=...
    def analyze(self, old_text: str, new_text: str, context_label: str = "Standard Update Check") -> AnalysisResult:
        pass