import re
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup


class HtmlCleaner:
    # Max parsing size (2MB) to prevent freezing on heavy sites
    MAX_HTML_SIZE = 2 * 1024 * 1024

    @staticmethod
    def clean(html: str) -> str:
        if not html:
            return ""

        # Safeguard against excessively large HTML
        if len(html) > HtmlCleaner.MAX_HTML_SIZE:
            print(f"⚠️ HTML too large ({len(html)} bytes). Truncating to 2MB to prevent freeze.")
            html = html[:HtmlCleaner.MAX_HTML_SIZE]

        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Extract essential metadata
            title = soup.title.string.strip() if soup.title else "No Title"

            # Remove non-content elements to reduce token usage
            for tag in soup(["script", "style", "footer", "nav", "header", "meta", "noscript", "svg", "iframe"]):
                tag.decompose()

            text = soup.get_text(separator=' ')

            # Optimize text: remove extra spaces and empty lines
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            clean_content = '\n'.join(lines)

            return f"PAGE_TITLE: {title}\nCONTENT:\n{clean_content}"
        except Exception as e:
            print(f"❌ Cleaner Error: {e}")
            return "Error cleaning text"

    def extract_links(self, raw_html: str, base_url: str) -> list:
        if not raw_html:
            return []

        if len(raw_html) > self.MAX_HTML_SIZE:
            raw_html = raw_html[:self.MAX_HTML_SIZE]

        try:
            soup = BeautifulSoup(raw_html, 'html.parser')
            links = []
            for a_tag in soup.find_all('a', href=True):
                href = a_tag['href']
                try:
                    # Convert relative URLs to absolute
                    full_url = urljoin(base_url, href)
                    # Remove URL anchors
                    full_url = full_url.split('#')[0]
                    links.append(full_url)
                except Exception:
                    continue

            # Return unique links only
            return list(set(links))
        except Exception:
            return []