from .chroma_store import get_collection
from .embedding_generator import embed


def retrieve(question: str, k: int = 4) -> list[dict]:
    result = get_collection().query(query_embeddings=embed([question]), n_results=k)
    return [{"text": text, "distance": distance, **meta} for text, meta, distance in
            zip(result["documents"][0], result["metadatas"][0], result["distances"][0])]
