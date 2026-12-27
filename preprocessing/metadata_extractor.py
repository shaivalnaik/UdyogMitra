import hashlib
import re

DEVANAGARI = re.compile(r"[\u0900-\u097f]")
LATIN = re.compile(r"[A-Za-z]")
# Signs that a Marathi PDF mapped its glyphs to the wrong Unicode characters
BROKEN = re.compile(r"\u0904|वव|(?<!\S)[\u093e-\u094d]|([\u093e-\u094c])\1|ीी|ुु|ेे")


def language(text: str) -> str:
    dev, lat = len(DEVANAGARI.findall(text)), len(LATIN.findall(text))
    share = dev / max(dev + lat, 1)
    return "mr" if share > 0.8 else "en" if share < 0.2 else "mixed"


def quality(text: str) -> str:
    words = [w for w in text.split() if DEVANAGARI.search(w)]
    if len(words) < 50:
        return "ok"
    bad = sum(1 for w in words if BROKEN.search(w))
    return "suspect" if bad / len(words) > 0.03 else "ok"


def extract_metadata(url: str, title: str, doc_type: str, text: str) -> dict:
    year = re.search(r"(?<!\d)(19[6-9]\d|20[0-2]\d)", url.rsplit("/", 1)[-1] + " " + title)
    return {
        "doc_id": hashlib.sha1(url.encode()).hexdigest()[:16],
        "url": url,
        "title": title.replace("Industry Department |", "").strip(),
        "type": doc_type,
        "language": language(text),
        "quality": quality(text),
        "year": int(year.group()) if year else None,
    }
