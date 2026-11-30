import os
import pickle
import logging
import numpy as np
import faiss
from typing import List, Dict, Any, Tuple
from app.config import INDEX_DIR

logger = logging.getLogger(__name__)

FAISS_INDEX_FILE = INDEX_DIR / "faiss.index"
FAISS_META_FILE = INDEX_DIR / "faiss_meta.pkl"


class VectorStore:
    def __init__(self, dimension: int = 384):
        self.dimension = dimension
        self.index = None
        self.metadata: List[Dict[str, Any]] = []
        self._init_or_load()

    def _init_or_load(self):
        """Loads index from disk if available, otherwise initializes a new FAISS IndexFlatIP."""
        if os.path.exists(FAISS_INDEX_FILE) and os.path.exists(FAISS_META_FILE):
            try:
                self.index = faiss.read_index(str(FAISS_INDEX_FILE))
                with open(FAISS_META_FILE, "rb") as f:
                    self.metadata = pickle.load(f)
                logger.info(f"Loaded FAISS index with {self.index.ntotal} vectors from disk.")
                return
            except Exception as e:
                logger.warning(f"Error loading FAISS index from disk ({e}). Creating new index.")

        # Inner Product with normalized embeddings = Cosine Similarity
        self.index = faiss.IndexFlatIP(self.dimension)
        self.metadata = []

    def save(self):
        """Persists the FAISS index and metadata to disk."""
        try:
            faiss.write_index(self.index, str(FAISS_INDEX_FILE))
            with open(FAISS_META_FILE, "wb") as f:
                pickle.dump(self.metadata, f)
            logger.info(f"FAISS index saved successfully ({self.index.ntotal} vectors).")
        except Exception as e:
            logger.error(f"Failed to save FAISS index: {e}")

    def add_vectors(self, embeddings: np.ndarray, chunk_records: List[Dict[str, Any]]) -> List[int]:
        """
        Adds normalized embeddings and their corresponding chunk metadata to the index.
        Returns list of assigned faiss positions.
        """
        if len(embeddings) == 0:
            return []

        start_pos = len(self.metadata)
        self.index.add(embeddings)

        assigned_positions = []
        for i, meta in enumerate(chunk_records):
            pos = start_pos + i
            meta_copy = dict(meta)
            meta_copy["faiss_pos"] = pos
            self.metadata.append(meta_copy)
            assigned_positions.append(pos)

        self.save()
        return assigned_positions

    def search(self, query_vector: np.ndarray, top_k: int = 4) -> List[Tuple[float, Dict[str, Any]]]:
        """
        Searches the index for the top_k most similar vectors.
        Returns list of (similarity_score, chunk_metadata).
        """
        if self.index.ntotal == 0:
            return []

        actual_k = min(top_k, self.index.ntotal)
        scores, indices = self.index.search(query_vector, actual_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx != -1 and idx < len(self.metadata):
                results.append((float(score), self.metadata[idx]))

        return results

    def reset_and_rebuild(self, all_embeddings: np.ndarray, all_metadata: List[Dict[str, Any]]):
        """
        Rebuilds the index completely from provided embeddings and metadata.
        Used when a document is deleted.
        """
        self.index = faiss.IndexFlatIP(self.dimension)
        self.metadata = []
        if len(all_embeddings) > 0:
            self.index.add(all_embeddings)
            self.metadata = all_metadata
        self.save()

    def get_total_vectors(self) -> int:
        return self.index.ntotal if self.index else 0


# Singleton vector store instance
_vector_store_instance = None


def get_vector_store() -> VectorStore:
    global _vector_store_instance
    if _vector_store_instance is None:
        _vector_store_instance = VectorStore()
    return _vector_store_instance
