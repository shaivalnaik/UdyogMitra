import json
from pathlib import Path

from .cleaner import clean_text
from .deduplicator import fingerprint
from .metadata_extractor import extract_metadata

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "data" / "raw" / "pages.jsonl"
OUT_DIR = ROOT / "data" / "processed"
SKIP = ("/site-map", "/screen-reader-access", "/global-search", "/feedback",
        "/industries-useful-link/", "/media-gallery/")
MIN_WORDS = 30


def process() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    seen, suspects = set(), []
    total = kept = 0
    with open(INPUT, encoding="utf-8") as src, \
         open(OUT_DIR / "documents.jsonl", "w", encoding="utf-8") as out:
        for line in src:
            total += 1
            raw = json.loads(line)
            if any(part in raw["url"] for part in SKIP):
                continue
            text = clean_text(raw["text"], raw["type"])
            key = fingerprint(text)
            if len(text.split()) < MIN_WORDS or key in seen:
                continue
            seen.add(key)
            doc = extract_metadata(raw["url"], raw["title"], raw["type"], text)
            if doc["quality"] == "suspect":
                suspects.append(doc["url"])
            out.write(json.dumps({**doc, "text": text}, ensure_ascii=False) + "\n")
            kept += 1
    (OUT_DIR / "needs_ocr.txt").write_text("\n".join(suspects), encoding="utf-8")
    print(f"Read {total}, kept {kept}, suspect Marathi text in {len(suspects)}")


if __name__ == "__main__":
    process()
