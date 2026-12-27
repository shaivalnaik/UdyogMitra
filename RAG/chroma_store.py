import chromadb

from .chunker import ROOT, load_chunks
from .embedding_generator import embed

DB_DIR = ROOT / "data" / "vector_db"
COLLECTION = "udyogmitra"
BATCH = 16


def get_collection():
    client = chromadb.PersistentClient(path=str(DB_DIR))
    return client.get_or_create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})


def build_index() -> None:
    chunks = load_chunks()
    collection = get_collection()
    done = set(collection.get(include=[])["ids"])
    todo = [c for c in chunks if c["id"] not in done]
    print(f"{len(chunks)} chunks, {len(todo)} to embed")
    for i in range(0, len(todo), BATCH):
        batch = todo[i:i + BATCH]
        collection.add(
            ids=[c["id"] for c in batch],
            documents=[c["text"] for c in batch],
            metadatas=[c["metadata"] for c in batch],
            embeddings=embed([c["text"] for c in batch]),
        )
        print(f"{min(i + BATCH, len(todo))}/{len(todo)}")
    print(f"Index has {collection.count()} chunks")


if __name__ == "__main__":
    build_index()
