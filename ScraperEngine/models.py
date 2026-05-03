from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

@dataclass
class ScrapingResult:
    """Scraping result model"""
    url: str
    success: bool
    clean_text: Optional[str] = None
    links: List[str] = field(default_factory=list)
    error_message: Optional[str] = None
    method_used: str = "Unknown"

@dataclass
class AnalysisResult:
    """AI Analysis result model"""
    score: int                  # Impact Score (0-100)
    confidence_score: int       # Confidence Score (0-100)
    bottom_line: str            # Bottom line forecast
    executive_summary: str      # Executive Summary (Bullet points)
    raw_data: Optional[Dict[str, Any]] = None # Raw information