from dataclasses import dataclass

from dataclasses import dataclass

@dataclass
class AnalysisResult:
    score: int                  # Impact score (0-100): Significance and potential change
    confidence_score: int       # Confidence score (0-100): Factual certainty
    bottom_line: str            # Bottom line: Single-sentence forecast
    executive_summary: str      # Executive summary: List of new facts and findings