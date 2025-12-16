import os
from ai_analysis.factory import AnalyzerFactory


# ==========================================
# זהו קובץ ה-Main (הסימולציה)
# ==========================================

def main():
    print("--- Starting AI Analyst System ---\n")

    # 1. הגדרות (במציאות זה יבוא מקובץ קונפיגורציה)
    # חובה: החלף את הטקסט למטה במפתח האמיתי שלך מ-OpenAI
    api_key = "AIzaSyCCb-PKwgidl2BA1L95-NdXNt5yHDzWjuY"

    # if api_key == "AIzaSyCCb-PKwgidl2BA1L95-NdXNt5yHDzWjuY":
    #    print("Error: Please insert a valid OpenAI API Key in main.py")
    #   return

    # 2. נכין נתונים מזויפים לבדיקה (Simulation Data)
    # נדמיין חברה שהייתה אפליקציית תמונות ועשתה פיבוט לסייבר
    old_website_text = """
    Welcome to SnapShare! The best place to share funny photos with friends.
    Download our iOS app today and start filtering your selfies.
    Pricing: Free for everyone.
    """

    new_website_text = """
    Welcome to SnapSec. AI-Powered Image Security for Enterprise.
    We detect deepfakes and manipulated media for government agencies.
    Contact sales for a demo.
    Pricing: Enterprise licensing starts at $50k/year.
    """

    print(f"Analyzing change from 'SnapShare' to 'SnapSec'...\n")

    try:
        # 3. יצירת המנוע (Factory Pattern)
        # זה המקביל ל: IAnalyzer analyzer = AnalyzerFactory.Create(...);
        analyzer = AnalyzerFactory.create_analyzer("gemini", api_key)

        # 4. ביצוע הניתוח
        result = analyzer.analyze(old_website_text, new_website_text)

        # 5. הצגת התוצאות (כמו Console.WriteLine)
        print("Done! Here is the analysis result:")
        print("-" * 40)
        print(f"SCORE:     {result.score}/100")
        print(f"CATEGORY:  {result.category}")
        print(f"SENTIMENT: {result.sentiment}")
        print("-" * 40)
        print(f"SUMMARY:   {result.executive_summary}")
        print("-" * 40)
        print(f"EVIDENCE:  {result.evidence}")

    except Exception as e:
        print(f"CRITICAL ERROR: {e}")


# המקביל ל-static void Main(string[] args)
if __name__ == "__main__":
    main()