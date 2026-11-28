import numpy as np
from sentence_transformers import SentenceTransformer
import logging

MODEL_NAME = "all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)
logger = logging.getLogger(__name__)

def embed(texts: list[str]) -> np.ndarray:
    """Turn a list of texts into normalized vectors (one row per text)."""
    if isinstance(texts, str):
        raise TypeError("Expected a list of strings, but received a string.")

    if not texts:
        embed_dim = model.get_embedding_dimension()
        return np.empty((0, embed_dim), dtype=np.float32)

    model_limit = model.max_seq_length

    for i, text in enumerate(texts):
        num_tokens = len(model.tokenizer.encode(text))
        if num_tokens > model_limit:
            logger.warning(
                "Text at index %d has %d tokens, exceeding the limit of %d. The text will be truncated.", 
                i, num_tokens, model_limit
            )

    embeddings = model.encode(texts, normalize_embeddings = True)
    return embeddings
