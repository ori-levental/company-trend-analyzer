from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

@dataclass
class ScrapingResult:
    """מודל תוצאות סריקה (היה קיים)"""
    url: str
    success: bool
    clean_text: Optional[str] = None
    links: List[str] = field(default_factory=list)
    error_message: Optional[str] = None
    method_used: str = "Unknown"

@dataclass
class AnalysisResult:
    """מודל תוצאות ניתוח AI (החדש)"""
    score: int                  # Impact Score (0-100)
    confidence_score: int       # Confidence Score (0-100)
    bottom_line: str            # שורה תחתונה
    executive_summary: str      # סיכום מנהלים
    raw_data: Optional[Dict[str, Any]] = None # מידע גולמי