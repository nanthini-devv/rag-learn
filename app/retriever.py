from app.embeddings import embed
from app.store import VectorStore

def retrieve(question:str, store: VectorStore, top_k: int = 5) -> list[dict]:
    """Embed the question and fetch the most similar chunks."""
    embed_ques = embed([question])[0]
    return store.search(embed_ques, top_k=top_k) 
