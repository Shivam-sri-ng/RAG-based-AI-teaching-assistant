import uuid
from typing import List, Dict, Any
from app.config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_text_sliding_window(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP
) -> List[str]:
    """
    Splits text into chunks of approximately `chunk_size` characters with `chunk_overlap`.
    Attempts to break cleanly on sentences/whitespace when possible.
    """
    if not text:
        return []

    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size
        if end >= text_length:
            chunk = text[start:].strip()
            if chunk:
                chunks.append(chunk)
            break

        # Look for sentence boundary or newline near the target end
        slice_boundary = text[start:end]
        last_period = max(slice_boundary.rfind(". "), slice_boundary.rfind(".\n"), slice_boundary.rfind("\n"))
        
        # If boundary found within the last 30% of the chunk, cut there
        if last_period > int(chunk_size * 0.7):
            actual_end = start + last_period + 1
        else:
            # Fall back to space boundary
            last_space = slice_boundary.rfind(" ")
            if last_space > int(chunk_size * 0.6):
                actual_end = start + last_space
            else:
                actual_end = end

        chunk = text[start:actual_end].strip()
        if chunk:
            chunks.append(chunk)

        # Move forward by chunk_size - chunk_overlap
        step = max(actual_end - start - chunk_overlap, 1)
        start += step

    return chunks


def process_document_pages_into_chunks(
    document_id: str,
    pages: List[Dict[str, Any]],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP
) -> List[Dict[str, Any]]:
    """
    Processes all pages of an ingested document into chunks with metadata.
    Returns: List of dicts with keys (chunk_id, document_id, page_number, text)
    """
    all_chunks = []
    
    for page in pages:
        page_num = page["page_number"]
        page_text = page["text"]
        
        page_chunks = chunk_text_sliding_window(page_text, chunk_size, chunk_overlap)
        
        for c_text in page_chunks:
            chunk_id = f"{document_id}_p{page_num}_{uuid.uuid4().hex[:8]}"
            all_chunks.append({
                "chunk_id": chunk_id,
                "document_id": document_id,
                "page_number": page_num,
                "text": c_text
            })

    return all_chunks
