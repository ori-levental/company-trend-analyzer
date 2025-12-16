from abc import ABC, abstractmethod
from .models import AnalysisResult


class BaseAnalyzer(ABC):
    """
    Abstract Base Class (Interface).
    Enforces that any analyzer must implement the 'analyze' method.
    """

    @abstractmethod
    def analyze(self, old_text: str, new_text: str) -> AnalysisResult:
        pass