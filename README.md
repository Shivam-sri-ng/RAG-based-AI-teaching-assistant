# RAG-Based AI Teaching Assistant
### An Intelligent Course-Material Question Answering System using Retrieval-Augmented Generation

**Submitted in Partial Fulfillment of the Requirements for Bachelor of Technology in Information Technology**  
*Session: 2026–2027*  
*Author:* **Shivam Srivastava (Roll No: 2400270139003)**  
*Supervisor:* **Assistant Professor Anupam Kumar Saini**  
*Institution:* **Ajay Kumar Garg Engineering College, Ghaziabad**  
*Affiliation:* **Dr. A.P.J. Abdul Kalam Technical University, Lucknow**

---

## 📖 1. Project Overview

The **RAG-Based AI Teaching Assistant** is an intelligent academic question-answering system developed specifically to assist students and instructors. Traditional Large Language Models often suffer from **hallucination** and lack knowledge of specific university course materials. This project implements a complete **Retrieval-Augmented Generation (RAG)** pipeline that indexes course documents (such as lecture notes, slides, and textbooks), performs semantic similarity search over dense vector embeddings, and generates answers that are **strictly grounded in course materials** with **verifiable page-level citations**.

---

## 🛠️ 2. Technologies and Tools (Chapter 5)

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Backend Framework** | FastAPI (Python 3.13) | High-performance asynchronous REST API |
| **Embedding Model** | Sentence-Transformers (`all-MiniLM-L6-v2`) | Encodes text chunks into 384-dimensional dense vectors |
| **Vector Store** | FAISS (`IndexFlatIP`) | Real-time exact Cosine Similarity search over vector embeddings |
| **Document Parser** | PyPDF / Clean text parser | Page-by-page text extraction and cleaning |
| **Database** | SQLite + Metadata Pickle | Persistent storage for document records, chunks, and sessions |
| **LLM Provider** | Gemini 1.5 Flash / Groq / OpenAI / Extractive Fallback | Generates pedagogical responses strictly from retrieved context |
| **Frontend** | React.js (Vite) + Lucide Icons | Responsive modern chat interface with citations and testing tools |

---

## 🏗️ 3. System Architecture & Pipeline (Chapter 4 & 6)

```
[ User (Student / Teacher) ]
            │  ▲
            │  │ (Question / Grounded Answer with Citations)
            ▼  │
┌───────────────────────────────────────────────┐
│       React.js Frontend Interface             │
│  - Document Management Panel                  │
│  - Chat Stream with Expandable Citations     │
│  - Architecture & Test Cases Modal            │
└──────────────────────┬────────────────────────┘
                       │ HTTP / REST API
                       ▼
┌───────────────────────────────────────────────┐
│           FastAPI Application Layer           │
│  - Ingestion (PyPDF Text Cleaning)            │
│  - Chunking (Sliding Window: 500c / 100c ovl) │
│  - Conversation Memory (Session context)      │
└──────────────┬──────────────────┬─────────────┘
               │                  │
               ▼                  ▼
┌──────────────────────────┐   ┌──────────────────────────┐
│  Sentence-Transformers   │   │  Generative LLM Engine   │
│  (all-MiniLM-L6-v2)      │   │  (Gemini / Groq / OpenAI)│
└──────────────┬───────────┘   └──────────────────────────┘
               │
               ▼
┌──────────────────────────┐
│    FAISS Vector Store    │
│  (Cosine Similarity)     │
└──────────────────────────┘
```

---

## 🚀 4. How to Run the Project

### Prerequisites
- Python 3.10+ (Tested on Python 3.13)
- Node.js v18+ and npm

### One-Click Launch (Windows)
Double click `start_all.bat` in the project root. This will automatically open both the FastAPI backend on port 8000 and the React frontend on port 5173.

### Manual Launch

#### Terminal 1: Backend
```powershell
# Navigate to workspace root
cd c:\Users\shubh\Desktop\Mini-project2026

# Activate virtual environment
.\venv\Scripts\activate

# Run FastAPI server
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
- API Docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/api/health`

#### Terminal 2: Frontend
```powershell
cd c:\Users\shubh\Desktop\Mini-project2026\frontend
npm run dev
```
- Open browser at: `http://localhost:5173`

---

## 📋 5. REST API Endpoints (Chapter 8)

### Document APIs
- `POST /api/documents/upload` - Upload course document (PDF/TXT), chunk, embed, and index into FAISS.
- `GET /api/documents` - List all indexed course documents.
- `DELETE /api/documents/{id}` - Remove document and rebuild FAISS index from remaining chunks.

### Chat APIs
- `POST /api/chat` - Submit a question and receive an answer strictly grounded in course materials with citations.
- `GET /api/chat/{session_id}` - Retrieve conversation history for a given session.
- `DELETE /api/chat/{session_id}` - Clear conversation history.

### System APIs
- `GET /api/health` - Check service status, document count, and vector store size.

---

## 🧪 6. Test Cases Verification (Chapter 10: Table 10.2)

| Test ID | Test Case | Expected Result | Live Implementation Status |
| :--- | :--- | :--- | :---: |
| **TC01** | Upload valid PDF | Document parsed, chunked, and indexed | **PASS** |
| **TC02** | Upload invalid file type | File is rejected with an error message | **PASS** |
| **TC03** | Embedding generation | Every chunk receives 384-d embedding vector | **PASS** |
| **TC04** | In-scope question | Relevant answer generated from course content | **PASS** |
| **TC05** | Source citation | Document name and page shown with answer | **PASS** |
| **TC06** | Out-of-scope question | Assistant states answer is not in material | **PASS** |
| **TC07** | Follow-up question | Answer reflects earlier conversation context | **PASS** |
| **TC08** | Empty query | System asks user to enter a question | **PASS** |
| **TC09** | Delete document | Document's chunks removed from retrieval | **PASS** |
| **TC10** | Clear chat | Conversation history is cleared | **PASS** |

> **Note:** The UI includes a built-in automated test runner. Click **"Test Cases"** in the top navigation bar to execute the complete verification suite live!
