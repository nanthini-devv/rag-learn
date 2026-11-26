def load_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as file:
        content = file.read()
    return content

# chunk_size: int =150, overlap: int =30
def chunk_text(text: str, chunk_size: int =40, overlap: int =8) -> list[str]:
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk_size or overlap")

    words = text.split()
    chunks = []
    step = chunk_size - overlap
    for start in range(0, len(words), step):
        chunk = " ".join(words[start: start+chunk_size])
        chunks.append(chunk)

        if start+chunk_size >= len(words):
            break
    return chunks

def create_chunks(chunks: list[str], filename: str) -> list[dict]:
    result = []
    for idx, chunk in enumerate(chunks):
        chunk_dict = {"id": f"{filename}:{idx}", "filename": filename, "text": chunk}
        result.append(chunk_dict)
    return result
