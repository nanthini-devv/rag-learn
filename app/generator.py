import httpx
import textwrap

LLM_MODEL = "qwen2.5:3b"
OLLAMA_URL = "http://localhost:11434/api/generate"
TIMEOUT = 120

def llm(prompt:str) -> str:
    payload = {"model": LLM_MODEL, 
        "prompt": prompt, 
        "stream": False, 
        "options": {
            "temperature": 0
        }}
    try:
        response = httpx.post(OLLAMA_URL, json=payload, timeout=TIMEOUT)
        response.raise_for_status()
        data = response.json()
        return data["response"]
    except httpx.ConnectError as e:
        raise RuntimeError("Cannot connect to Ollama!") from e
    except httpx.HTTPStatusError as e:
        raise RuntimeError(f"Ollama returned HTTP {e.response.status_code}") from e

def build_prompt(question:str, chunks:list[dict]) -> str:
    rules = textwrap.dedent(""" 
        You are a helpful assistant that answers questions using ONLY the context below.
        Rules:
        1. Use only the information in the context.
        2. If the context does not contain the answer, reply exactly: I don't know.
        3. Keep the answer short and direct.
        """).strip()
    ch = []
    for idx, chunk in enumerate(chunks, start=1):
        res = f"[{idx}] {chunk['text']}"
        ch.append(res)
    context = "\n\n".join(ch)
    prompt = "\n\n".join([
        rules,
        f"Context:\n{context}",
        f"Question:{question}",
        "Answer:",
    ]) 
    return prompt

def answer(question:str, chunks:list[dict]) -> dict:
    if not chunks:
        return {"answer": "I don't know", "sources": []}
    prompt = build_prompt(question, chunks)
    response = llm(prompt)
    result = {"answer": response, "sources": chunks}
    return result
