from urllib.parse import urldefrag, urljoin, urlparse

from bs4 import BeautifulSoup

from . import scraper_config as cfg


def is_allowed(url: str) -> bool:
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or parts.netloc != urlparse(cfg.BASE_URL).netloc:
        return False
    path = parts.path.lower()
    if path.endswith(cfg.SKIP_EXTENSIONS) or path.startswith(cfg.SKIP_PATHS):
        return False
    if path.endswith(".pdf"):
        return True
    return any(path == p or path.startswith(p + "/") for p in cfg.ALLOWED_PREFIXES)


def discover_links(html: str, page_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    links = []
    for tag in soup.find_all("a", href=True):
        url = urldefrag(urljoin(page_url, tag["href"].strip()))[0]
        if is_allowed(url) and url not in links:
            links.append(url)
    return links
