import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS_FILE = ROOT / "data" / "processed" / "documents.jsonl"
CHUNK_WORDS = 250
OVERLAP_WORDS = 40


def split_text(text: str) -> list[str]:
    words = text.split()
    step = CHUNK_WORDS - OVERLAP_WORDS
    return [" ".join(words[i:i + CHUNK_WORDS])
            for i in range(0, max(len(words) - OVERLAP_WORDS, 1), step)]


def load_chunks(include_suspect: bool = False) -> list[dict]:
    chunks, seen = [], set()
    with open(DOCS_FILE, encoding="utf-8") as f:
        for line in f:
            doc = json.loads(line)
            if doc["quality"] != "ok" and not include_suspect:
                continue
            for n, piece in enumerate(split_text(doc["text"])):
                if piece in seen:
                    continue
                seen.add(piece)
                chunks.append({
                    "id": f"{doc['doc_id']}-{n}",
                    "text": f"{doc['title']}\n{piece}",
                    "metadata": {"url": doc["url"], "title": doc["title"],
                                 "language": doc["language"], "type": doc["type"]},
                })
    return chunks
