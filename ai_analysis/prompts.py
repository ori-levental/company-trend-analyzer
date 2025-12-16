class PromptManager:
    # The static system instruction
    SYSTEM_PROMPT = """
    You are a Senior Venture Capital Analyst monitoring startup websites.
    Compare the OLD and NEW versions of the website text.
    Identify strategic pivots, product changes, or target audience shifts.
    Ignore minor design changes or typos.

    Return a JSON object with this exact structure:
    {
        "score": (0-100 integer),
        "category": (string: "Pivot", "Major Update", "Minor Update", "No Change"),
        "executive_summary": (string),
        "sentiment": (string),
        "evidence": (list of strings - quotes proving the change)
    }
    """

    @staticmethod
    def build_user_message(old_text: str, new_text: str) -> str:
        """Formats the two texts into a clear message for the AI."""
        return f"--- OLD VERSION ---\n{old_text}\n\n--- NEW VERSION ---\n{new_text}"