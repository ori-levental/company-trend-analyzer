from dataclasses import dataclass

@dataclass
class AnalysisResult:
    score: int                  # Impact Score (0-100): פוטנציאל השינוי / חשיבות
    confidence_score: int       # Confidence Score (0-100): רמת הביטחון בעובדות
    bottom_line: str            # שורה תחתונה: משפט תחזית אחד
    executive_summary: str      # סיכום מנהלים: רשימת עובדות (מה חדש)