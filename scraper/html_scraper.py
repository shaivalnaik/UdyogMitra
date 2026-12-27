import trafilatura
from bs4 import BeautifulSoup


def extract_html(html: str) -> tuple[str, str]:
    """Return (title, main text) of an HTML page."""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    text = trafilatura.extract(html, include_tables=True) or ""
    return title, text
