from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class ScrapingResult:
    url: str
    success: bool
    clean_text: Optional[str] = None
    links: List[str] = field(default_factory=list)
    error_message: Optional[str] = None
    method_used: str = "Unknown"