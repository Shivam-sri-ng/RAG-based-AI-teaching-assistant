import React, { useState, useRef } from "react";
import { Upload, FileText, Trash2, CheckCircle2, AlertCircle, RefreshCw, Sparkles, FolderOpen } from "lucide-react";
import { uploadDocument, deleteDocument } from "../api/client";

export default function DocumentPanel({ documents, onDocumentsChange, onSelectQuestion }) {
  const [isUploading, setIsUploading] = useState(false);
  const [uploadError, setUploadError] = useState("");
  const [uploadSuccess, setUploadSuccess] = useState("");
  const fileInputRef = useRef(null);

  const handleFileUpload = async (file) => {
    if (!file) return;

    // Reset status
    setUploadError("");
    setUploadSuccess("");

    // Validate extension
    const allowed = [".pdf", ".txt", ".md"];
    const ext = "." + file.name.split(".").pop().toLowerCase();
    if (!allowed.includes(ext)) {
      setUploadError(`File rejected: Unsupported format '${ext}'. Only PDF and TXT/MD files are supported (Test Case TC02).`);
      return;
    }

    setIsUploading(true);
    try {
      const doc = await uploadDocument(file);
      setUploadSuccess(`Successfully ingested "${doc.file_name}" into FAISS index (${doc.chunk_count} chunks generated across ${doc.total_pages} page(s)).`);
      if (fileInputRef.current) fileInputRef.current.value = "";
      onDocumentsChange();
    } catch (err) {
      setUploadError(err.message || "Upload processing error");
    } finally {
      setIsUploading(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileUpload(e.dataTransfer.files[0]);
    }
  };

  const handleDelete = async (docId, fileName) => {
    if (!window.confirm(`Are you sure you want to remove "${fileName}" from the knowledge base? Chunks will be deleted and the FAISS index will be re-indexed (TC09).`)) {
      return;
    }
    try {
      await deleteDocument(docId);
      onDocumentsChange();
    } catch (err) {
      alert("Failed to delete document: " + err.message);
    }
  };

  return (
    <aside className="document-panel">
      <div className="panel-header">
        <div className="panel-title-group">
          <FolderOpen size={18} className="panel-icon" />
          <h2>Course Knowledge Base</h2>
        </div>
        <span className="doc-count-tag">{documents.length} File(s)</span>
      </div>

      {/* Upload Dropzone */}
      <div
        className={`upload-dropzone ${isUploading ? "uploading" : ""}`}
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current && fileInputRef.current.click()}
      >
        <input
          type="file"
          ref={fileInputRef}
          style={{ display: "none" }}
          accept=".pdf,.txt,.md"
          onChange={(e) => e.target.files && handleFileUpload(e.target.files[0])}
        />
        {isUploading ? (
          <div className="upload-loading-state">
            <RefreshCw className="spin-icon" size={28} />
            <p className="upload-title">Processing & Indexing Document...</p>
            <span className="upload-sub">Parsing pages, chunking text, generating embeddings & updating FAISS index</span>
          </div>
        ) : (
          <div className="upload-idle-state">
            <div className="upload-icon-circle">
              <Upload size={22} />
            </div>
            <p className="upload-title">Click to upload or drag & drop</p>
            <span className="upload-sub">Course Lecture Notes, Slides, Textbooks (PDF or TXT)</span>
          </div>
        )}
      </div>

      {/* Status Messages */}
      {uploadError && (
        <div className="alert-box alert-error">
          <AlertCircle size={16} />
          <span>{uploadError}</span>
        </div>
      )}
      {uploadSuccess && (
        <div className="alert-box alert-success">
          <CheckCircle2 size={16} />
          <span>{uploadSuccess}</span>
        </div>
      )}

      {/* Indexed Documents List */}
      <div className="document-list-section">
        <h3 className="section-title">Indexed Course Documents (FAISS)</h3>
        {documents.length === 0 ? (
          <div className="empty-docs-placeholder">
            <FileText size={32} />
            <p>No course documents uploaded yet.</p>
            <span>Upload a course syllabus or lecture notes to begin answering doubts.</span>
          </div>
        ) : (
          <div className="documents-scrollable-list">
            {documents.map((doc) => (
              <div key={doc.document_id} className="doc-card">
                <div className="doc-card-icon">
                  <FileText size={20} />
                </div>
                <div className="doc-card-info">
                  <h4 className="doc-filename" title={doc.file_name}>{doc.file_name}</h4>
                  <div className="doc-metadata-row">
                    <span className="meta-badge">{doc.total_pages} {doc.total_pages === 1 ? "page" : "pages"}</span>
                    <span className="meta-badge chunk-badge">{doc.chunk_count} chunks</span>
                    <span className="doc-timestamp">{doc.uploaded_at?.split(" ")[0]}</span>
                  </div>
                </div>
                <button
                  className="doc-delete-btn"
                  title="Remove from FAISS index (TC09)"
                  onClick={() => handleDelete(doc.document_id, doc.file_name)}
                >
                  <Trash2 size={15} />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Study Helper Prompts */}
      <div className="study-helper-box">
        <div className="helper-header">
          <Sparkles size={15} className="sparkle-icon" />
          <span>Sample Student Doubts:</span>
        </div>
        <div className="sample-prompts-list">
          <button
            className="sample-prompt-chip"
            onClick={() => onSelectQuestion("What are the primary process states in an OS?")}
          >
            What are the process states?
          </button>
          <button
            className="sample-prompt-chip"
            onClick={() => onSelectQuestion("What are the four Coffman conditions for a deadlock?")}
          >
            Coffman conditions for deadlock?
          </button>
          <button
            className="sample-prompt-chip"
            onClick={() => onSelectQuestion("Explain Round Robin CPU scheduling and time quantum.")}
          >
            Round Robin scheduling?
          </button>
          <button
            className="sample-prompt-chip out-of-scope-test"
            onClick={() => onSelectQuestion("Explain photosynthesis in green plants.")}
            title="Tests Out-of-Scope Question Handling (TC06)"
          >
            Out-of-Scope Test (Photosynthesis)
          </button>
        </div>
      </div>
    </aside>
  );
}
