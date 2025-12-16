# models.py
from dataclasses import dataclass, field
from typing import List

@dataclass
class AnalysisResult:
    """
    מבנה הנתונים שחוזר מה-AI.
    """
    score: int                  # ציון 0-100 למידת השינוי
    category: str               # קטגוריה: Pivot, Feature Update, etc.
    bottom_line: str            # <<< חדש: שורה תחתונה ממוקדת
    executive_summary: str      # סיכום קצר (לא חופר)
    sentiment: str              # Positive, Negative, Neutral
    evidence: List[str] = field(default_factory=list) # הוכחות מהטקסט