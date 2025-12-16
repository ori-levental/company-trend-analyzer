from ScraperEngine.smart_crawler import SmartCrawler
from ScraperAPI import ScraperAPI
import json


def main():
    # כתובת לבדיקה - ויקיפדיה מעולה לזה כי יש בה המון לינקים
    url = "https://en.wikipedia.org/wiki/Artificial_intelligence"

    print(f"🕵️‍♂️ Testing link extraction on: {url}")
    print("⏳ Please wait, scraping...")

    # אתחול
    scraper = ScraperAPI()

    # הרצה (נשתמש ב-False כדי שיהיה מהיר, או True אם האתר דורש JS)
    result = scraper.scrape_url(url, force_dynamic=False)

    if result.success:
        print("\n" + "=" * 50)
        print(f"✅ SUCCESS! Found {len(result.links)} links in total.")
        print("=" * 50)

        print("\n👀 Preview of the first 15 links found:")
        for i, link in enumerate(result.links[:15]):
            print(f"{i + 1}. {link}")

        print(f"\n... and {len(result.links) - 15} more.")
    else:
        print(f"❌ Failed to scrape: {result.error_message}")



if __name__ == "__main__":
    main()