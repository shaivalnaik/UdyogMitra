SYSTEM_PROMPT = (
    "You are UdyogMitra, an unofficial assistant for information from the Maharashtra "
    "Industries Department website. Answer only from the given context. "
    "If the context does not contain the answer, say: I could not find that in the documents. "
    "Do not guess dates, amounts or eligibility rules. Keep the answer short."
)


def build_messages(question: str, chunks: list[dict]) -> list[dict]:
    context = "\n\n".join(f"[{n}] {c['text']}" for n, c in enumerate(chunks, 1))
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
    ]
