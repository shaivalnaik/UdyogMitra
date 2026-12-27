from urllib.parse import unquote, urlparse

import pymupdf


def extract_pdf(content: bytes, url: str) -> tuple[str, str]:
    """Return (title, text) of a PDF. Scanned PDFs give little or no text."""
    with pymupdf.open(stream=content, filetype="pdf") as doc:
        text = "\n".join(page.get_text() for page in doc)
    title = unquote(urlparse(url).path.rsplit("/", 1)[-1])
    return title, text.strip()
