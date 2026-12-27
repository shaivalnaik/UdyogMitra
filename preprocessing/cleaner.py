import re
import unicodedata

# Fragments typical of legacy (non-Unicode) Marathi fonts extracted as Latin junk
LEGACY = re.compile(r"[\u0080-\u00bf\u00c0-\u00ff]|[A-Za-z]\$|\$[A-Za-z]|keâ|[A-Za-z][`{}~][A-Za-z]|"
                    r"[a-z]{2}[A-Z][a-z]|ef[a-z]e|eer|³|µ")
PAGE_NUMBER = re.compile(r"^\s*(page\s*)?[\d\u0966-\u096f]{1,4}\s*\.?\s*$", re.I)
CHATBOT = re.compile(r"(Learn more\s*)?Our interactive chatbot is designed.*", re.S)


def is_garbled(line: str) -> bool:
    words = line.split()
    if not words:
        return False
    bad = sum(1 for w in words if LEGACY.search(w))
    return bad / len(words) > 0.3


def clean_text(text: str, doc_type: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"[\x00-\x08\x0b-\x1f\ufffd\ue000-\uf8ff]", "", text)
    if doc_type == "html":
        text = CHATBOT.sub("", text)
        text = re.sub(r"Download \([^)]*\)", "", text)
    lines = []
    for line in text.split("\n"):
        line = re.sub(r"[ \t\u00a0\u2003]+", " ", line).strip()
        if line and not PAGE_NUMBER.match(line) and not is_garbled(line):
            lines.append(line)
    return "\n".join(lines)
