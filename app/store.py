import numpy as np

# Old VectorStore Implemention - Phase 1

"""

class VectorStore():
    # Keep chunks and their vectors in memory and search them. #
    
    def __init__(self, dim: int = 384):
        # Start with an empty store for vectors of size dim. #
        self.dim = dim
        self.chunks = []
        self.vectors = np.empty((0, dim), np.float32)

    def add(self, chunks:list[dict], vectors:np.ndarray):
        # Save chunks with their matching vectors. #
        if vectors.ndim != 2:
            raise ValueError("Vectors must be a 2D numpy array")

        if vectors.shape[1] != self.dim:
            raise ValueError("Vector dimension does not match store dimension")

        if len(chunks) != vectors.shape[0]:
            raise ValueError("Number of chunks and vectors must be same!")

        self.chunks.extend(chunks)
        self.vectors = np.vstack([self.vectors, vectors])

    def search(self, query_vector: np.ndarray, top_k:int=5) -> list[dict]:
        # Return the top_k chunks most similar to the query vector. #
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

"""

# New VectorStore - ChromaDB

class VectorStore():
    def __init__(self, client, name:str = "docs", dim: int = 384):
        self.name = name
        self.dim = dim
        # get_or_create_collection configures the collection's vector index to calculate similarity using cosine distance instead of the default squared L2 (Euclidean) distance.
        self.collection = client.get_or_create_collection(
            name=self.name, 
            metadata={"hnsw:space": "cosine"}
        )

    def add(self, chunks:list[dict], vectors:np.ndarray):
        if vectors.ndim != 2:
            raise ValueError("Vectors must be a 2D numpy array")

        if vectors.shape[1] != self.dim:
            raise ValueError("Vector dimension does not match store dimension")

        if len(chunks) != vectors.shape[0]:
            raise ValueError("Number of chunks and vectors must be same!")

        ids = []
        documents = []
        metadatas = []

        for chunk in chunks:
            ids.append(chunk["id"])
            documents.append(chunk["text"])
            metadata = {
                "filename": chunk["filename"],
            }
            if chunk["page"] is not None:
                metadata["page"] = chunk["page"]
            metadatas.append(metadata)
        embeddings = vectors.tolist()
        self.collection.add(
            ids=ids, 
            embeddings=embeddings, 
            documents=documents, 
            metadatas=metadatas
        )

    def search(self, query_vector: np.ndarray, top_k:int=5):
        if top_k < 1:
            raise ValueError("top_k must be greater than or equal to 1")

        count = self.count()
        if count == 0:
            return []

        res = self.collection.query(query_embeddings=[query_vector.tolist()], n_results=min(top_k, count))
        ids = res["ids"][0]
        documents = res["documents"][0]
        metadatas = res["metadatas"][0]
        distances = res["distances"][0]

        results = []
        for id, document, metadata, distance in zip(ids, documents, metadatas, distances):
            results.append({"id": id, "filename": metadata["filename"], "text": document, "page": metadata.get("page"), "score": 1 - distance})
        return results
    
    def count(self) -> int:
        return self.collection.count()

    def has_file(self, filename: str) -> bool:
        result = self.collection.get(
            where={"filename": filename}, 
            limit=1
        )
        return bool(result["ids"])
