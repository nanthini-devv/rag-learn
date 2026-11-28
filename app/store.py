import numpy as np

class VectorStore():
    """Keep chunks and their vectors in memory and search them."""
    
    def __init__(self, dim: int = 384):
        """Start with an empty store for vectors of size dim."""
        self.dim = dim
        self.chunks = []
        self.vectors = np.empty((0, dim), np.float32)

    def add(self, chunks:list[dict], vectors:np.ndarray):
        """Save chunks with their matching vectors."""
        if vectors.ndim != 2:
            raise ValueError("Vectors must be a 2D numpy array")

        if vectors.shape[1] != self.dim:
            raise ValueError("Vector dimension does not match store dimension")

        if len(chunks) != vectors.shape[0]:
            raise ValueError("Number of chunks and vectors must be same!")

        self.chunks.extend(chunks)
        self.vectors = np.vstack([self.vectors, vectors])

    def search(self, query_vector: np.ndarray, top_k:int=5) -> list[dict]:
        """Return the top_k chunks most similar to the query vector."""
        if top_k < 1:
            raise ValueError("top_k must be greater than or equal to 1")
        results = []
        if not self.chunks:
            return []
        scores = self.vectors @ query_vector
        rank_scores = np.argsort(scores)[::-1]
        top_indices = rank_scores[:top_k]
        for idx in top_indices:
            chunk_score = {**self.chunks[idx], "score": float(scores[idx])}
            results.append(chunk_score)
        return results
