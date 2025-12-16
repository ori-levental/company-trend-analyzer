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