import React, { useState } from "react";
import { X, Layers, GitCommit, Database, Cpu } from "lucide-react";

export default function SystemSpecsModal({ onClose }) {
  const [activeTab, setActiveTab] = useState("architecture");

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-container specs-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-group">
            <Layers className="modal-icon" size={22} />
            <div>
              <h3>System Design & Architecture (Chapter 4)</h3>
              <p className="modal-sub">RAG-Based AI Teaching Assistant — System Engineering Artifacts</p>
            </div>
          </div>
          <button className="modal-close-btn" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        {/* Tab Navigation */}
        <div className="specs-tab-bar">
          <button
            className={`tab-btn ${activeTab === "architecture" ? "active" : ""}`}
            onClick={() => setActiveTab("architecture")}
          >
            4.1 System Architecture
          </button>
          <button
            className={`tab-btn ${activeTab === "dfd0" ? "active" : ""}`}
            onClick={() => setActiveTab("dfd0")}
          >
            4.4.1 DFD Level 0 (Context)
          </button>
          <button
            className={`tab-btn ${activeTab === "dfd1" ? "active" : ""}`}
            onClick={() => setActiveTab("dfd1")}
          >
            4.4.2 DFD Level 1 (Decomposition)
          </button>
          <button
            className={`tab-btn ${activeTab === "erd" ? "active" : ""}`}
            onClick={() => setActiveTab("erd")}
          >
            4.5 Entity Relationship
          </button>
        </div>

        {/* Tab Content */}
        <div className="specs-content-body">
          {activeTab === "architecture" && (
            <div className="diagram-view">
              <h4>Layered Architecture (Section 4.1)</h4>
              <div className="architecture-diagram-card">
                <div className="arch-layer ui-layer">
                  <div className="layer-badge">Presentation Layer</div>
                  <div className="layer-title">React.js Web Interface</div>
                  <div className="layer-desc">Chat Window • Drag-and-Drop Document Uploader • Expandable Citations</div>
                </div>
                <div className="arch-arrow">⇅ REST API (HTTP / JSON)</div>
                <div className="arch-layer app-layer">
                  <div className="layer-badge">Application & Logic Layer</div>
                  <div className="layer-title">FastAPI Backend (Python 3.13)</div>
                  <div className="layer-desc">Ingestion • Text Cleaning • Sliding-Window Overlapping Chunking • Conversation Memory</div>
                </div>
                <div className="arch-arrow">⇅ Embedding Vectors & Semantic Matching</div>
                <div className="arch-dual-row">
                  <div className="arch-layer ai-layer">
                    <div className="layer-badge">Embedding & Retrieval</div>
                    <div className="layer-title">Sentence-Transformers & FAISS</div>
                    <div className="layer-desc">all-MiniLM-L6-v2 (384-d) • Inner Product Cosine Index</div>
                  </div>
                  <div className="arch-layer llm-layer">
                    <div className="layer-badge">Generative LLM Layer</div>
                    <div className="layer-title">Grounded Answer Generator</div>
                    <div className="layer-desc">Google Gemini / OpenAI / Groq with Strict Prompt Grounding</div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === "dfd0" && (
            <div className="diagram-view">
              <h4>Figure 4.3: DFD Level 0 – Context Diagram</h4>
              <div className="dfd-card">
                <div className="dfd-flow-row">
                  <div className="dfd-entity user-entity">
                    <strong>User</strong>
                    <span>(Student / Teacher)</span>
                  </div>
                  <div className="dfd-flows">
                    <div className="flow-line forward">Course documents, questions ➔</div>
                    <div className="flow-line backward">⬅ Answers with source references</div>
                  </div>
                  <div className="dfd-process-circle">
                    <strong>0.0</strong>
                    <span>RAG-Based AI Teaching Assistant</span>
                  </div>
                  <div className="dfd-flows">
                    <div className="flow-line forward">Prompt (question + context) ➔</div>
                    <div className="flow-line backward">⬅ Generated answer text</div>
                  </div>
                  <div className="dfd-entity external-entity">
                    <strong>LLM Service</strong>
                    <span>(Generative Model)</span>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === "dfd1" && (
            <div className="diagram-view">
              <h4>Figure 4.4: DFD Level 1 – Process Decomposition</h4>
              <div className="dfd1-grid">
                <div className="dfd1-step">
                  <span className="step-num">1.0</span>
                  <strong>Document Ingestion</strong>
                  <p>Validates & parses PDF/text page-by-page</p>
                </div>
                <div className="dfd1-step">
                  <span className="step-num">2.0</span>
                  <strong>Text Chunking</strong>
                  <p>Fixed size sliding window (500 chars) with 100 char overlap</p>
                </div>
                <div className="dfd1-step">
                  <span className="step-num">3.0</span>
                  <strong>Embedding Generation</strong>
                  <p>all-MiniLM-L6-v2 vectorization</p>
                </div>
                <div className="dfd1-step">
                  <span className="step-num">4.0</span>
                  <strong>Vector Indexing</strong>
                  <p>Stores vectors in FAISS index & metadata in SQLite</p>
                </div>
                <div className="dfd1-step">
                  <span className="step-num">5.0</span>
                  <strong>Query Processing</strong>
                  <p>Receives natural language student doubt</p>
                </div>
                <div className="dfd1-step">
                  <span className="step-num">6.0</span>
                  <strong>Context Retrieval</strong>
                  <p>Cosine similarity search with threshold filtering</p>
                </div>
                <div className="dfd1-step">
                  <span className="step-num">7.0</span>
                  <strong>Prompt Construction</strong>
                  <p>Injects retrieved context passages & conversation history</p>
                </div>
                <div className="dfd1-step">
                  <span className="step-num">8.0</span>
                  <strong>Answer Generation</strong>
                  <p>Produces grounded response citing source docs & pages</p>
                </div>
              </div>
            </div>
          )}

          {activeTab === "erd" && (
            <div className="diagram-view">
              <h4>Figure 4.5: Entity Relationship Diagram (Chapter 7)</h4>
              <div className="erd-container">
                <div className="erd-entity-card">
                  <div className="erd-entity-title">Document</div>
                  <div className="erd-fields">
                    <span className="pk">PK document_id : String</span>
                    <span>file_name : String</span>
                    <span>total_pages : Integer</span>
                    <span>uploaded_at : DateTime</span>
                    <span>chunk_count : Integer</span>
                  </div>
                </div>
                <div className="erd-rel">1 : N</div>
                <div className="erd-entity-card">
                  <div className="erd-entity-title">Chunk</div>
                  <div className="erd-fields">
                    <span className="pk">PK chunk_id : String</span>
                    <span className="fk">FK document_id : String</span>
                    <span>page_number : Integer</span>
                    <span>text : String</span>
                    <span>faiss_pos : Integer</span>
                  </div>
                </div>
                <div className="erd-rel">1 : N</div>
                <div className="erd-entity-card">
                  <div className="erd-entity-title">Conversation</div>
                  <div className="erd-fields">
                    <span className="pk">PK session_id : String</span>
                    <span>created_at : DateTime</span>
                  </div>
                </div>
                <div className="erd-rel">1 : N</div>
                <div className="erd-entity-card">
                  <div className="erd-entity-title">Message</div>
                  <div className="erd-fields">
                    <span className="pk">PK id : Integer</span>
                    <span className="fk">FK session_id : String</span>
                    <span>role : String</span>
                    <span>content : String</span>
                    <span>sources_json : Text</span>
                    <span>timestamp : DateTime</span>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
