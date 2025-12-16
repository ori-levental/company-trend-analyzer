import os
from ai_analysis.factory import AnalyzerFactory


def main():
    print("--- Starting AI Analyst System (Complex Test) ---\n")

    # =====================================================
    # ⚠️ שים כאן את המפתח שעבד לך מקודם!
    # =====================================================
    api_key = "AIzaSyCCb-PKwgidl2BA1L95-NdXNt5yHDzWjuY"

    # טקסט 1: האתר הישן (B2C - מוזיקה לריכוז)
    old_website_text = """
    Welcome to FocusFlow.
    The #1 Music App for Students and Creators.

    Struggling to study? Our lo-fi beats help you get in the zone.
    - Curated playlists for deep work.
    - Pomodoro timer included.
    - Student discount: Only $4.99/month.

    "FocusFlow saved my finals!" - Sarah, NYU Student.
    Join 50,000 happy users today.
    """

    # טקסט 2: האתר החדש (B2B - מעקב עובדים)
    new_website_text = """
    Welcome to FocusFlow Enterprise.
    Workforce Analytics & Employee Monitoring Platform.

    Maximize your team's output with AI-driven insights.
    - Track screen activity and active hours in real-time.
    - Detect idle time and non-work related browsing.
    - Generate productivity reports for HR and Management.

    Pricing: Custom Enterprise Plans (Min. 50 seats).
    "FocusFlow helped us increase team velocity by 30%." - VP Engineering, TechCorp.
    Request a Demo today.
    """

    print(f"Analyzing complex strategic shift for 'FocusFlow'...\n")

    try:
        # שימוש במודל שעבד לך (Flash)
        analyzer = AnalyzerFactory.create_analyzer("gemini", api_key)

        result = analyzer.analyze(old_website_text, new_website_text)

        print("Done! Analysis Result:")
        print("=" * 60)
        print(f"SCORE:     {result.score}/100")
        print(f"CATEGORY:  {result.category}")
        print(f"SENTIMENT: {result.sentiment}")
        print("-" * 60)
        print(f"SUMMARY:   {result.executive_summary}")
        print("-" * 60)
        print("EVIDENCE FOUND:")
        for item in result.evidence:
            print(f" - {item}")
        print("=" * 60)

    except Exception as e:
        print(f"CRITICAL ERROR: {e}")


if __name__ == "__main__":
    main()