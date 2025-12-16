from dataclasses import dataclass, field
from typing import List

@dataclass
class AnalysisResult:
    """
    DTO class representing the structured analysis from the AI.
    Equivalent to a C# POCO class.
    """
    score: int                  # 0-100 impact score
    category: str               # e.g., "Pivot", "Feature Update"
    executive_summary: str      # Brief explanation for investors
    sentiment: str              # "Positive", "Negative", "Neutral"
    evidence: List[str] = field(default_factory=list) # List of quotes