import re
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup


class HtmlCleaner:
    @staticmethod
    def clean(html: str) -> str:
        if not html: return ""
        soup = BeautifulSoup(html, 'html.parser')

        # חילוץ מטא-דאטה חשוב ל-AI
        title = soup.title.string.strip() if soup.title else "No Title"

        # הסרת אלמנטים לא רלוונטיים לניתוח תוכן
        for tag in soup(["script", "style", "footer", "nav", "header", "meta", "noscript"]):
            tag.decompose()

        text = soup.get_text(separator=' ')

        # אופטימיזציה של טקסט (הסרת רווחים כפולים ושורות ריקות לחיסכון בטוקנים)
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        clean_content = '\n'.join(lines)

        return f"PAGE_TITLE: {title}\nCONTENT:\n{clean_content}"

    def extract_links(self, raw_html: str, base_url: str) -> list:
        soup = BeautifulSoup(raw_html, 'html.parser')
        links = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            # הפיכת לינקים יחסיים למלאים
            full_url = urljoin(base_url, href)
            # הסרת "עוגנים" (שאריות של # בתוך הדף)
            full_url = full_url.split('#')[0]
            links.append(full_url)
        return list(set(links))  # הסרת כפילויות