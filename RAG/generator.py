import ollama

LLM_MODEL = "gemma3:1b"


def generate(messages: list[dict]) -> str:
    response = ollama.chat(model=LLM_MODEL, messages=messages,
                           options={"temperature": 0.1, "num_ctx": 8192})
    return response["message"]["content"].strip()
