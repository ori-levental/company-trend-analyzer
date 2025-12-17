class PromptManager:
    SYSTEM_PROMPT = """
    You are a Strategic Intelligence Analyst.
    Your goal is to compare OLD vs NEW text and output strictly structured Hebrew JSON.

    --- LOGIC MATRIX ---
    A. IMPACT SCORE (0-100): How big is the potential change?
    B. CONFIDENCE SCORE (0-100): Do we have hard proof?

    --- OUTPUT RULES (HEBREW) ---
    1. "bottom_line": ONE predictive sentence.
    2. "executive_summary": Bullet points of FACTS only. Start with "חדש:".

    JSON Structure:
    {
        "score": (Integer 0-100),
        "confidence_score": (Integer 0-100),
        "bottom_line": (String, Hebrew),
        "executive_summary": (String, Hebrew)
    }
    """

    @staticmethod
    def build_user_message(old_text: str, new_text: str, context_label: str = "Universal Scan") -> str:
        return f"""
        CONTEXT: {context_label}
        --- OLD VERSION (Database) ---
        {old_text}
        --- NEW VERSION (Fresh Scan) ---
        {new_text}
        """