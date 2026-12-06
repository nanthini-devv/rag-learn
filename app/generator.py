import httpx
import textwrap
import os

LLM_MODEL = "qwen2.5:3b"
ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_URL = f"{ollama_host}/api/generate"
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "120"))

class LLMUnavailableError(RuntimeError):
    """Raised when Ollama can't be reached or returns an error."""
    pass

def llm(prompt:str) -> str:
    """Send a prompt to the local Ollama model and return its reply."""
    payload = {"model": LLM_MODEL, 
        "prompt": prompt, 
        "stream": False, 
        "options": {
            "temperature": 0
        }}
    try:
        response = httpx.post(OLLAMA_URL, json=payload, timeout=OLLAMA_TIMEOUT)
        response.raise_for_status()
        data = response.json()
        return data["response"]
    except httpx.HTTPError as e:
        raise LLMUnavailableError("Ollama is unavailable") from e

def build_prompt(question:str, chunks:list[dict]) -> str:
    """Combine the rules, numbered chunks and question into one prompt."""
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
    """Generate an answer from the chunks, or "I don't know" if there are none."""
    if not chunks:
        return {"answer": "I don't know", "sources": []}
    prompt = build_prompt(question, chunks)
    response = llm(prompt)
    result = {"answer": response, "sources": chunks}
    return result
