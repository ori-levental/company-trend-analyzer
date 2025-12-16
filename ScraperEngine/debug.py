# check_engine.py
from ScraperEngine import ScraperAPI


def test_system():
    # 1. הפעלת המנוע (כמו התנעה של רכב)
    print("🚀 Initializing Scraper Engine...")
    scraper = ScraperAPI()

    # --- מבחן 1: אתר פשוט (סטטי) ---
    print("\n------------------------------------------------")
    print("🧪 Test 1: Static Website (Wikipedia)")
    url_static = "https://en.wikipedia.org/wiki/Startup_company"

    # שימוש רגיל (ברירת מחדל בלי דפדפן כבד)
    result_1 = scraper.scrape_url(url_static, force_dynamic=False)

    if result_1.success:
        print(f"✅ Success!")
        print(f"🛠️  Method Used: {result_1.method_used}")  # צריך להיות Requests
        print(f"📄 Content Length: {len(result_1.clean_text)} characters")
        print(f"👀 Preview: {result_1.clean_text[:100]}...")
    else:
        print(f"❌ Failed: {result_1.error_message}")

    # --- מבחן 2: אתר מורכב (דינמי) ---
    print("\n------------------------------------------------")
    print("🧪 Test 2: Dynamic Website (OpenAI - Requires JS)")
    url_dynamic = "https://openai.com/"

    # כאן אנחנו מכריחים שימוש בדפדפן (Selenium)
    result_2 = scraper.scrape_url(url_dynamic, force_dynamic=True)

    if result_2.success:
        print(f"✅ Success!")
        print(f"🛠️  Method Used: {result_2.method_used}")  # צריך להיות Selenium
        print(f"📄 Content Length: {len(result_2.clean_text)} characters")
        print(f"👀 Preview: {result_2.clean_text[:100]}...")
    else:
        print(f"❌ Failed: {result_2.error_message}")

    print("\n------------------------------------------------")
    print("🏁 Tests Completed.")


if __name__ == "__main__":
    test_system()