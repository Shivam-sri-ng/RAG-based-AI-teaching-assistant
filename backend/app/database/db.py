import sqlite3
import json
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.config import DB_PATH
from app.models.schemas import DocumentRecord, ChunkRecord, MessageRecord, SourceCitation


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Documents table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        document_id TEXT PRIMARY KEY,
        file_name TEXT NOT NULL,
        total_pages INTEGER NOT NULL,
        uploaded_at TEXT NOT NULL,
        chunk_count INTEGER NOT NULL,
        file_path TEXT NOT NULL
    )
    """)

    # Chunks table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chunks (
        chunk_id TEXT PRIMARY KEY,
        document_id TEXT NOT NULL,
        page_number INTEGER NOT NULL,
        text TEXT NOT NULL,
        faiss_pos INTEGER NOT NULL,
        FOREIGN KEY (document_id) REFERENCES documents (document_id) ON DELETE CASCADE
    )
    """)

    # Conversations table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS conversations (
        session_id TEXT PRIMARY KEY,
        created_at TEXT NOT NULL
    )
    """)

    # Messages table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        sources_json TEXT,
        timestamp TEXT NOT NULL,
        FOREIGN KEY (session_id) REFERENCES conversations (session_id) ON DELETE CASCADE
    )
    """)

    conn.commit()
    conn.close()


def save_document(doc: DocumentRecord, file_path: str, chunks_data: List[Dict[str, Any]]):
    """
    Saves document metadata and its corresponding chunks.
    chunks_data: list of dicts with keys (chunk_id, page_number, text, faiss_pos)
    """
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT OR REPLACE INTO documents (document_id, file_name, total_pages, uploaded_at, chunk_count, file_path)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (doc.document_id, doc.file_name, doc.total_pages, doc.uploaded_at, doc.chunk_count, file_path))

        for c in chunks_data:
            cursor.execute("""
                INSERT OR REPLACE INTO chunks (chunk_id, document_id, page_number, text, faiss_pos)
                VALUES (?, ?, ?, ?, ?)
            """, (c["chunk_id"], doc.document_id, c["page_number"], c["text"], c["faiss_pos"]))

        conn.commit()
    finally:
        conn.close()


def get_all_documents() -> List[DocumentRecord]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT document_id, file_name, total_pages, uploaded_at, chunk_count FROM documents ORDER BY uploaded_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [
        DocumentRecord(
            document_id=row["document_id"],
            file_name=row["file_name"],
            total_pages=row["total_pages"],
            uploaded_at=row["uploaded_at"],
            chunk_count=row["chunk_count"]
        ) for row in rows
    ]


def get_document_by_id(document_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM documents WHERE document_id = ?", (document_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def get_document_chunks(document_id: str) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM chunks WHERE document_id = ?", (document_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_chunks() -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.chunk_id, c.document_id, c.page_number, c.text, c.faiss_pos, d.file_name 
        FROM chunks c
        JOIN documents d ON c.document_id = d.document_id
        ORDER BY c.faiss_pos ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_document_record(document_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM chunks WHERE document_id = ?", (document_id,))
    cursor.execute("DELETE FROM documents WHERE document_id = ?", (document_id,))
    conn.commit()
    conn.close()


def ensure_session(session_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT session_id FROM conversations WHERE session_id = ?", (session_id,))
    if not cursor.fetchone():
        cursor.execute("INSERT INTO conversations (session_id, created_at) VALUES (?, ?)", 
                       (session_id, datetime.now().isoformat()))
        conn.commit()
    conn.close()


def save_message(session_id: str, role: str, content: str, sources: Optional[List[SourceCitation]] = None):
    ensure_session(session_id)
    conn = get_connection()
    cursor = conn.cursor()
    sources_json = json.dumps([s.model_dump() for s in sources]) if sources else None
    cursor.execute("""
        INSERT INTO messages (session_id, role, content, sources_json, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, (session_id, role, content, sources_json, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_conversation_history(session_id: str) -> List[MessageRecord]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT role, content, sources_json, timestamp 
        FROM messages 
        WHERE session_id = ? 
        ORDER BY id ASC
    """, (session_id,))
    rows = cursor.fetchall()
    conn.close()
    
    result = []
    for row in rows:
        sources = None
        if row["sources_json"]:
            try:
                sources_data = json.loads(row["sources_json"])
                sources = [SourceCitation(**item) for item in sources_data]
            except Exception:
                sources = []
        result.append(MessageRecord(
            role=row["role"],
            content=row["content"],
            sources=sources,
            timestamp=row["timestamp"]
        ))
    return result


def clear_conversation_history(session_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
    cursor.execute("DELETE FROM conversations WHERE session_id = ?", (session_id,))
    conn.commit()
    conn.close()


# Initialize database upon import
init_db()
