

import os
import uuid
import logging
from datetime import datetime
from pathlib import Path
from typing import List

from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import (
    UPLOAD_DIR,
    EMBEDDING_MODEL_NAME,
    LLM_PROVIDER,
    SAMPLE_DIR
)
from app.models.schemas import (
    DocumentRecord,
    ChatRequest,
    ChatResponse,
    HealthResponse,
    MessageRecord
)
from app.database.db import (
    save_document,
    get_all_documents,
    get_document_by_id,
    delete_document_record,
    get_all_chunks,
    get_conversation_history,
    clear_conversation_history
)
from app.modules.ingestion import ingest_document
from app.modules.chunking import process_document_pages_into_chunks
from app.modules.embedding import generate_embeddings
from app.modules.vector_store import get_vector_store
from app.modules.retrieval import retrieve_relevant_chunks
from app.modules.prompt import construct_prompt
from app.modules.generator import generate_answer
from app.modules.memory import get_memory

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("RAG-Teaching-Assistant")

app = FastAPI(
    title="RAG-Based AI Teaching Assistant API",
    description="An Intelligent Course-Material Question Answering System using Retrieval-Augmented Generation",
    version="1.0.0"
)

# CORS setup for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    """Seeds sample course material if database is currently empty."""
    docs = get_all_documents()
    if not docs:
        logger.info("Database empty on startup. Seeding sample academic lecture notes...")
        seed_sample_course_material()


def seed_sample_course_material():
    """Creates a sample course document on Computer Science / OS Concepts to allow instant testing."""
    sample_filename = "CS401_Operating_Systems_Lecture_Notes.txt"
    sample_file_path = SAMPLE_DIR / sample_filename
    
    if not sample_file_path.exists():
        sample_content = """Unit 1: Introduction to Operating Systems and Process Management

Page 1: Operating System Fundamentals
An Operating System (OS) is system software that manages computer hardware, software resources, and provides common services for computer programs. The core objectives of an operating system are resource allocation, hardware abstraction, program execution control, and providing a convenient user interface. Key types of operating systems include Batch Systems, Time-Sharing Systems, Distributed Systems, Real-Time Systems, and Embedded Systems. The kernel is the central, privileged core of the OS responsible for memory management, process scheduling, I/O management, and interrupt handling.

Page 2: Process Management and Process States
A process is defined as a program in execution. A process contains program code (text section), current activity represented by the program counter and processor registers, a process stack for temporary data (function parameters, return addresses, local variables), a data section containing global variables, and a heap for dynamic memory allocation. The primary process states are:
1. New: The process is being created.
2. Ready: The process is waiting to be assigned to a processor.
3. Running: Instructions are being executed by the CPU.
4. Waiting (Blocked): The process is waiting for some event to occur (such as I/O completion).
5. Terminated: The process has finished execution.
Process Control Block (PCB) is the data structure maintained by the OS for every process, containing Process ID (PID), process state, CPU registers, scheduling information, memory limits, and list of open files.

Page 3: CPU Scheduling Algorithms
CPU scheduling is the basis of multi-programmed operating systems. When the CPU becomes idle, the OS must select one of the processes in the ready queue to be executed. The main scheduling algorithms are:
1. First-Come, First-Served (FCFS): Non-preemptive scheduling where the process requesting the CPU first is allocated the CPU first. It can suffer from the Convoy Effect.
2. Shortest Job Next / Shortest Job First (SJF): Allocates CPU to the process with the smallest execution burst time. It is provably optimal in giving minimum average waiting time, but future CPU burst time cannot be predicted easily.
3. Round Robin (RR): Designed for time-sharing systems. Each process is assigned a fixed time slice called a time quantum (typically 10 to 100 milliseconds). After the quantum expires, the process is preempted and put at the end of the ready queue.
4. Priority Scheduling: Each process is assigned a priority number. Higher priority processes run first. A known issue is starvation of low priority processes, which is solved by Aging (gradually increasing the priority of waiting processes).

Page 4: Inter-Process Communication and Synchronization
Processes running concurrently in an operating system may be independent processes or cooperating processes. Cooperating processes require an Inter-Process Communication (IPC) mechanism to exchange data. The two fundamental IPC models are Shared Memory and Message Passing.
A Critical Section is a piece of code that accesses shared resources (like shared memory or files) that must not be concurrently accessed by more than one process. Any valid solution to the critical section problem must satisfy three requirements:
1. Mutual Exclusion: If process P is executing in its critical section, no other processes can execute in their critical sections.
2. Progress: If no process is executing in its critical section and some processes wish to enter, only those processes not in their remainder section can participate in the decision of which will enter next.
3. Bounded Waiting: There must be a bound or limit on the number of times that other processes are allowed to enter their critical sections after a process has made a request to enter.

Page 5: Semaphores and Deadlocks
A Semaphore is a synchronization tool introduced by Edsger Dijkstra. A semaphore S is an integer variable accessed only through two standard atomic operations: wait() (also called P) and signal() (also called V).
- wait(S): decrements S. If S is negative or zero, the process waits.
- signal(S): increments S.
Binary semaphores take values 0 or 1 and act as mutex locks. Counting semaphores can range over an unrestricted integer domain to control access to a resource pool of multiple instances.
A Deadlock is a situation where a set of processes are blocked because each process is holding a resource and waiting for another resource acquired by some other process.
The four Coffman conditions necessary for a deadlock to arise are:
1. Mutual Exclusion: At least one resource is held in a non-shareable mode.
2. Hold and Wait: A process is holding at least one resource and waiting to acquire additional resources.
3. No Preemption: Resources cannot be preempted; a resource can be released only voluntarily by the process holding it.
4. Circular Wait: A closed chain of processes exists such that each process holds at least one resource needed by the next process in the chain.
"""
        with open(sample_file_path, "w", encoding="utf-8") as f:
            f.write(sample_content)

    try:
        total_pages, pages = ingest_document(str(sample_file_path))
        doc_id = f"doc_{uuid.uuid4().hex[:8]}"
        doc_record = DocumentRecord(
            document_id=doc_id,
            file_name=sample_filename,
            total_pages=total_pages,
            uploaded_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            chunk_count=0
        )
        chunks = process_document_pages_into_chunks(doc_id, pages)
        doc_record.chunk_count = len(chunks)

        texts = [c["text"] for c in chunks]
        embeddings = generate_embeddings(texts)
        
        vector_store = get_vector_store()
        positions = vector_store.add_vectors(embeddings, chunks)

        for i, pos in enumerate(positions):
            chunks[i]["faiss_pos"] = pos

        save_document(doc_record, str(sample_file_path), chunks)
        logger.info(f"Sample course material seeded successfully with {len(chunks)} chunks.")
    except Exception as e:
        logger.error(f"Error seeding sample course material: {e}")


# ==========================================
# 8.1 Document APIs
# ==========================================

@app.post("/api/documents/upload", response_model=DocumentRecord)
async def upload_document(file: UploadFile = File(...)):
    """
    FR01, FR02, FR03, FR04, TC01, TC02:
    Accepts PDF or TXT file, parses pages, chunks content, creates embeddings,
    and indexes into FAISS and SQLite.
    """
    filename = file.filename
    if not filename:
        raise HTTPException(status_code=400, detail="Filename cannot be empty.")

    ext = Path(filename).suffix.lower()
    if ext not in [".pdf", ".txt", ".md"]:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type '{ext}'. Only PDF and TXT/MD files are allowed (TC02)."
        )

    # Save uploaded file
    doc_id = f"doc_{uuid.uuid4().hex[:8]}"
    saved_filename = f"{doc_id}_{filename}"
    saved_path = UPLOAD_DIR / saved_filename

    try:
        content = await file.read()
        with open(saved_path, "wb") as f:
            f.write(content)

        # 1. Ingestion
        total_pages, pages = ingest_document(str(saved_path))
        if not pages:
            raise HTTPException(status_code=400, detail="Document contains no extractable text.")

        # 2. Chunking
        chunks = process_document_pages_into_chunks(doc_id, pages)

        # 3. Embedding Generation
        texts = [c["text"] for c in chunks]
        embeddings = generate_embeddings(texts)

        # 4. Vector Store Indexing
        vector_store = get_vector_store()
        positions = vector_store.add_vectors(embeddings, chunks)

        for i, pos in enumerate(positions):
            chunks[i]["faiss_pos"] = pos

        # 5. Database Save
        doc_record = DocumentRecord(
            document_id=doc_id,
            file_name=filename,
            total_pages=total_pages,
            uploaded_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            chunk_count=len(chunks)
        )
        save_document(doc_record, str(saved_path), chunks)

        return doc_record

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to process document {filename}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(e)}")


@app.get("/api/documents", response_model=List[DocumentRecord])
def list_documents():
    """Lists all indexed course documents (FR11)."""
    return get_all_documents()


@app.delete("/api/documents/{document_id}")
def delete_document(document_id: str):
    """
    Removes a document and its chunks from the database and FAISS index (FR11, TC09).
    """
    doc = get_document_by_id(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    # Remove from SQLite
    delete_document_record(document_id)

    # Delete physical file if exists
    file_path = doc.get("file_path")
    if file_path and os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception as e:
            logger.warning(f"Could not remove file {file_path}: {e}")

    # Rebuild FAISS index from remaining chunks in DB
    remaining_chunks = get_all_chunks()
    vector_store = get_vector_store()

    if remaining_chunks:
        texts = [c["text"] for c in remaining_chunks]
        embeddings = generate_embeddings(texts)
        for i, c in enumerate(remaining_chunks):
            c["faiss_pos"] = i
        vector_store.reset_and_rebuild(embeddings, remaining_chunks)
    else:
        # Reset empty index
        vector_store.reset_and_rebuild(generate_embeddings([]), [])

    return {"message": f"Document '{doc['file_name']}' successfully removed from system."}


# ==========================================
# 8.2 Chat APIs
# ==========================================

@app.post("/api/chat", response_model=ChatResponse)
def submit_question(request: ChatRequest):
    """
    FR05, FR06, FR07, FR08, FR09, FR10, TC04, TC05, TC06, TC07, TC08:
    Answers a student question strictly grounded in course materials.
    """
    # TC08: Empty query check
    question = request.question.strip() if request.question else ""
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty. Please enter your doubt (TC08).")

    session_id = request.session_id or f"session_{uuid.uuid4().hex[:8]}"
    memory = get_memory()

    # 1. Retrieve relevant course chunks (FR06)
    retrieved_chunks = retrieve_relevant_chunks(question)

    # 2. Retrieve recent conversation history for follow-ups (FR09, TC07)
    recent_history = memory.get_context_history(session_id)

    # 3. Construct grounded prompt (Chapter 6.6)
    prompt = construct_prompt(question, retrieved_chunks, recent_history)

    # 4. Generate answer with citations (FR07, FR08, FR10)
    answer, citations, is_out_of_scope = generate_answer(
        prompt=prompt,
        question=question,
        retrieved_chunks=retrieved_chunks,
        api_key_override=request.api_key,
        provider_override=request.provider
    )

    # 5. Save conversation turns to memory
    memory.record_turn(session_id, role="user", content=question)
    memory.record_turn(session_id, role="assistant", content=answer, sources=citations)

    return ChatResponse(
        session_id=session_id,
        question=question,
        answer=answer,
        sources=citations,
        is_out_of_scope=is_out_of_scope
    )


@app.get("/api/chat/{session_id}", response_model=List[MessageRecord])
def get_chat_history(session_id: str):
    """Retrieves conversation history for a given session (FR09)."""
    return get_conversation_history(session_id)


@app.delete("/api/chat/{session_id}")
def clear_chat(session_id: str):
    """Clears conversation history for the session (TC10)."""
    clear_conversation_history(session_id)
    return {"message": "Chat history cleared successfully (TC10)."}


# ==========================================
# 8.3 System APIs
# ==========================================

@app.get("/api/health", response_model=HealthResponse)
def health_check():
    """Returns system status, index statistics, and module readiness."""
    docs = get_all_documents()
    vector_store = get_vector_store()
    return HealthResponse(
        status="healthy",
        total_documents=len(docs),
        total_chunks=vector_store.get_total_vectors(),
        embedding_model=EMBEDDING_MODEL_NAME,
        llm_provider=LLM_PROVIDER
    )
