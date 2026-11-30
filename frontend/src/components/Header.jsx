import React from "react";
import { BookOpen, Database, ShieldCheck, Activity, Cpu, Sliders, CheckSquare, Layers } from "lucide-react";

export default function Header({ health, onOpenSpecs, onOpenTests, onOpenSettings }) {
  const isHealthy = health && health.status === "healthy";

  return (
    <header className="app-header">
      <div className="header-brand">
        <div className="brand-logo-container">
          <BookOpen className="brand-icon" />
          <div className="brand-pulse"></div>
        </div>
        <div className="brand-titles">
          <div className="project-title-row">
            <h1>RAG-BASED AI TEACHING ASSISTANT</h1>
            <span className="badge academic-badge">B.Tech IT 2026–2027</span>
          </div>
          <p className="project-subtitle">
            An Intelligent Course-Material Question Answering System using Retrieval-Augmented Generation
          </p>
          <div className="author-meta">
            <span>By: <strong>Shivam Srivastava</strong> (2400270139003)</span>
            <span className="dot-divider">•</span>
            <span>Supervisor: <strong>Asst. Prof. Anupam Kumar Saini</strong></span>
            <span className="dot-divider">•</span>
            <span>AKGEC, Ghaziabad (AKTU)</span>
          </div>
        </div>
      </div>

      <div className="header-actions">
        {/* Live Vector DB Status Pill */}
        <div className={`status-pill ${isHealthy ? "status-online" : "status-offline"}`}>
          <div className="status-indicator"></div>
          <div className="status-text">
            <span className="status-label">{isHealthy ? "FAISS Index Active" : "Connecting..."}</span>
            <span className="status-sub">
              {health ? `${health.total_chunks} chunks / ${health.total_documents} doc(s)` : "all-MiniLM-L6-v2"}
            </span>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="header-nav-buttons">
          <button className="nav-btn" onClick={onOpenSpecs} title="View Architecture, DFD & ER Diagram">
            <Layers size={16} />
            <span>Architecture & DFD</span>
          </button>
          <button className="nav-btn" onClick={onOpenTests} title="Run Test Cases TC01-TC10">
            <CheckSquare size={16} />
            <span>Test Cases</span>
          </button>
          <button className="nav-btn" onClick={onOpenSettings} title="Configure LLM & API Keys">
            <Sliders size={16} />
            <span>Config</span>
          </button>
        </div>
      </div>
    </header>
  );
}
