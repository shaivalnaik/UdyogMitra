import json, faiss, numpy as np, ollama


def embed(texts):
    v = np.array(ollama.embed(model="bge-m3", input=texts)["embeddings"], dtype="float32")
    faiss.normalize_L2(v)
    return v


chunks, seen = [], set()
for line in open("kb.jsonl", encoding="utf-8"):
    d = json.loads(line)
    w = d["text"].split()
    for i in range(0, len(w), 210):
        c = " ".join(w[i:i+250])
        if c not in seen:
            seen.add(c)
            chunks.append({"text": d["title"] + "\n" + c, "url": d["url"]})


vecs = np.vstack([embed([c["text"] for c in chunks[i:i+32]])
                  for i in range(0, len(chunks), 32)])
index = faiss.IndexFlatIP(vecs.shape[1]); index.add(vecs)


while q := input("\nQuestion: "):
    _, ids = index.search(embed([q]), 4)
    hits = [chunks[i] for i in ids[0] if i >= 0]
    context = "\n\n---\n\n".join(h["text"] for h in hits)
    prompt = f"""Answer using only the context. If the answer is not there, say "I don't know".


Context:
{context}


Question: {q}"""
    res = ollama.chat(model="gemma3:1b", messages=[{"role": "user", "content": prompt}],
                      options={"temperature": 0.1, "num_ctx": 8192})
    print(res["message"]["content"])
    print("Sources:", *{h["url"] for h in hits}, sep="\n")