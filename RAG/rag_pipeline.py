from .generator import generate
from .prompt import build_messages
from .retriever import retrieve


def answer(question: str) -> dict:
    chunks = retrieve(question)
    if not chunks:
        return {"answer": "The index is empty. Run: python -m RAG.chroma_store", "sources": []}
    sources = list(dict.fromkeys(c["url"] for c in chunks))
    return {"answer": generate(build_messages(question, chunks)), "sources": sources}


if __name__ == "__main__":
    while question := input("\nQuestion (Enter to quit): ").strip():
        result = answer(question)
        print(f"\n{result['answer']}\n\nSources:")
        print("\n".join(result["sources"]))
