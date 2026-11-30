import logging
from typing import List, Dict, Any, Tuple
from app.config import TOP_K_RETRIEVAL, SIMILARITY_THRESHOLD
from app.modules.embedding import generate_query_embedding
from app.modules.vector_store import get_vector_store
from app.database.db import get_document_by_id

logger = logging.getLogger(__name__)


def retrieve_relevant_chunks(
    query: str,
    top_k: int = TOP_K_RETRIEVAL,
    threshold: float = SIMILARITY_THRESHOLD
) -> List[Dict[str, Any]]:
    """
    Embeds the user query and retrieves top-k chunks from FAISS vector store.
    Filters out chunks whose similarity score falls below `threshold`.
    Returns list of dicts with:
    {
      "chunk_id": str,
      "document_id": str,
      "document_name": str,
      "page_number": int,
      "text": str,
      "score": float
    }
    """
    vector_store = get_vector_store()
    if vector_store.get_total_vectors() == 0:
        logger.info("Vector store is empty, no chunks to retrieve.")
        return []

    # 1. Generate query embedding
    query_vec = generate_query_embedding(query)

    # 2. Search FAISS index
    raw_results = vector_store.search(query_vec, top_k=top_k)

    # 3. Filter by threshold and populate document name
    filtered_results = []
    doc_cache = {}

    for score, chunk_meta in raw_results:
        # Check similarity threshold
        if score < threshold:
            logger.info(f"Chunk {chunk_meta.get('chunk_id')} discarded: score {score:.4f} < threshold {threshold}")
            continue

        doc_id = chunk_meta.get("document_id")
        if doc_id not in doc_cache:
            doc_rec = get_document_by_id(doc_id)
            doc_cache[doc_id] = doc_rec["file_name"] if doc_rec else "Course Document"

        filtered_results.append({
            "chunk_id": chunk_meta.get("chunk_id"),
            "document_id": doc_id,
            "document_name": doc_cache[doc_id],
            "page_number": chunk_meta.get("page_number", 1),
            "text": chunk_meta.get("text", ""),
            "score": round(score, 4)
        })

    logger.info(f"Retrieved {len(filtered_results)} chunks above threshold {threshold} for query: '{query}'")
    return filtered_results
