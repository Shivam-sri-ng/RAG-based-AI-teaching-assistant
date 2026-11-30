import logging
import numpy as np
from typing import List
from app.config import EMBEDDING_MODEL_NAME

logger = logging.getLogger(__name__)

_model_instance = None
_embedding_dim = 384  # Default dimension for all-MiniLM-L6-v2


def get_embedding_model():
    """
    Lazy singleton loader for the SentenceTransformer model.
    """
    global _model_instance
    if _model_instance is None:
        try:
            from sentence_transformers import SentenceTransformer
            logger.info(f"Loading SentenceTransformer model: {EMBEDDING_MODEL_NAME}...")
            _model_instance = SentenceTransformer(EMBEDDING_MODEL_NAME)
            logger.info("SentenceTransformer model loaded successfully.")
        except Exception as e:
            logger.warning(f"Could not load SentenceTransformer ({e}). Falling back to lightweight semantic encoder.")
            _model_instance = None
    return _model_instance


def _fallback_dense_embedding(texts: List[str], dim: int = 384) -> np.ndarray:
    """
    Deterministic fallback dense vector generator using hashed n-grams & character frequencies
    if sentence-transformers is not yet ready or running in lightweight mode.
    """
    vectors = []
    for text in texts:
        vec = np.zeros(dim, dtype=np.float32)
        words = text.lower().split()
        for i, word in enumerate(words):
            h = hash(word) % dim
            weight = 1.0 / (1.0 + np.log(1 + i))
            vec[h] += weight
        # Normalize to unit sphere
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        else:
            vec[0] = 1.0
        vectors.append(vec)
    return np.array(vectors, dtype=np.float32)


def generate_embeddings(texts: List[str]) -> np.ndarray:
    """
    Generates normalized dense embedding vectors for a list of strings.
    Returns: 2D numpy array of shape (N, dim), normalized for Cosine Similarity.
    """
    if not texts:
        return np.empty((0, _embedding_dim), dtype=np.float32)

    model = get_embedding_model()
    if model is not None:
        # Sentence-Transformers encode with normalization
        embeddings = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
        return embeddings.astype(np.float32)
    else:
        return _fallback_dense_embedding(texts, dim=_embedding_dim)


def generate_query_embedding(query: str) -> np.ndarray:
    """
    Generates a single normalized dense embedding for a query.
    Returns: 2D numpy array of shape (1, dim).
    """
    res = generate_embeddings([query])
    return res
