import hashlib
import re


def fingerprint(text: str) -> str:
    """Same hash for texts that differ only in spacing or letter case."""
    return hashlib.sha1(re.sub(r"\s+", "", text).lower().encode()).hexdigest()
