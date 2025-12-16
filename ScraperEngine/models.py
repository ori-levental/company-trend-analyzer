from dataclasses import dataclass
from typing import Optional

@dataclass
class ScrapingResult:
    url: str
    success: bool
    clean_text: Optional[str] = None
    error_message: Optional[str] = None
    method_used: str = "unknown"