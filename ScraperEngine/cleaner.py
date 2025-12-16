from urllib.parse import urljoin

from bs4 import BeautifulSoup




class HtmlCleaner:
    @staticmethod
    def clean(html: str) -> str:
        if not html: return ""
        soup = BeautifulSoup(html, 'html.parser')

        # ניקוי רעשים לפי ההוראות
        for tag in soup(["script", "style", "footer", "nav", "header", "meta"]):
            tag.decompose()

        text = soup.get_text(separator=' ')
        return '\n'.join([line.strip() for line in text.splitlines() if line.strip()])

        # בתוך המחלקה HtmlCleaner

    def extract_links(self, raw_html: str, base_url: str) -> list:
        """
        מחזיר רשימה של כל הלינקים (URLs) שנמצאו בדף
        """
        soup = BeautifulSoup(raw_html, 'html.parser')
        links = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            # הופך לינקים יחסיים (/about) למלאים (https://site.com/about)
            full_url = urljoin(base_url, href)
            links.append(full_url)
        return list(set(links)) # מסיר כפילויות


