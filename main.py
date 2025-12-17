import unittest
import os
from dotenv import load_dotenv
from ai_analysis.factory import AnalyzerFactory

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")


class TestUniversalBrain(unittest.TestCase):

    def setUp(self):
        if not API_KEY:
            self.fail("API Key is missing!")
        self.analyzer = AnalyzerFactory.create_analyzer("gemini", API_KEY)

    def print_report(self, title, result):
        print("\n" + "=" * 50)
        print(f"🧪 מבחן: {title}")
        print("-" * 50)
        print(f"🔮 שורה תחתונה: {result.bottom_line}")
        print(f"\n📊 חשיבות (Impact):  {result.score}/100")
        print(f"🔒 ביטחון (Confidence): {result.confidence_score}/100")
        print("\n📝 מה חדש:")
        print(result.executive_summary)
        print("=" * 50 + "\n")

    def test_all_scenarios(self):
        # --- תרחיש 1: מילה אחת (פוטנציאל גבוה, ביטחון נמוך) ---
        print("\n🚀 מריץ תרחיש 1: מילה אחת דרמטית...")
        old_1 = "We are a leading provider."
        new_1 = "We are a GLOBAL provider."

        res_1 = self.analyzer.analyze(old_1, new_1)
        self.print_report("שינוי מילה (Global)", res_1)

        self.assertGreater(res_1.score, 40)
        self.assertLess(res_1.confidence_score, 40)

        # --- תרחיש 2: שינוי מחיר מוצדק (פוטנציאל נמוך, ביטחון גבוה) ---
        print("\n🚀 מריץ תרחיש 2: עובדות יבשות ומספרים...")

        old_2 = """
        Plan A: $10/month.
        Includes: Basic Support, 5GB Storage.
        """

        # שינוי הגיוני: המחיר עלה, אבל קיבלנו פי 10 אחסון
        new_2 = """
        Plan A: $12/month.
        Includes: Priority Support, 50GB Cloud Storage.
        """

        res_2 = self.analyzer.analyze(old_2, new_2)
        self.print_report("שינוי מחיר ושירות", res_2)

        # הציפייה:
        # חשיבות: נמוכה/בינונית (זה לא פיבוט, סתם שדרוג חבילה).
        # ביטחון: גבוה מאוד (כי כתוב במפורש 50GB ו-$12).
        self.assertLess(res_2.score, 50, "Small price hike is not a pivot")
        self.assertGreater(res_2.confidence_score, 80, "Numbers are hard facts")


if __name__ == '__main__':
    unittest.main()