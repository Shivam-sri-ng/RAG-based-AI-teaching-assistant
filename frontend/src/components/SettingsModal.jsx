import React, { useState } from "react";
import { X, Sliders, Key, Cpu, Check, HelpCircle } from "lucide-react";

export default function SettingsModal({ onClose, config, onSaveConfig }) {
  const [apiKey, setApiKey] = useState(config.apiKey || "");
  const [provider, setProvider] = useState(config.provider || "auto");
  const [isSaved, setIsSaved] = useState(false);

  const handleSave = (e) => {
    e.preventDefault();
    onSaveConfig({ apiKey, provider });
    setIsSaved(true);
    setTimeout(() => {
      setIsSaved(false);
      onClose();
    }, 800);
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-container settings-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-group">
            <Sliders className="modal-icon" size={22} />
            <div>
              <h3>Model Configuration & Settings</h3>
              <p className="modal-sub">Configure LLM Provider, API Keys, and RAG Hyperparameters</p>
            </div>
          </div>
          <button className="modal-close-btn" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        <form onSubmit={handleSave} className="settings-form">
          <div className="form-group">
            <label className="form-label">
              <span>LLM Provider</span>
              <span className="label-tip">Selected engine for generative answers</span>
            </label>
            <select
              className="form-select"
              value={provider}
              onChange={(e) => setProvider(e.target.value)}
            >
              <option value="auto">Auto-Detect (Local Extractive if no key, Cloud if key present)</option>
              <option value="gemini">Google Gemini 1.5 Flash (Recommended)</option>
              <option value="groq">Groq (Llama-3.1-8b-Instant)</option>
              <option value="openai">OpenAI (GPT-4o-Mini)</option>
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">
              <span>API Key (Optional)</span>
              <span className="label-tip">Local pedagogical generation works automatically even without a key</span>
            </label>
            <div className="input-with-icon">
              <Key size={16} className="field-icon" />
              <input
                type="password"
                className="form-input"
                placeholder="AIzaSy... / gsk_... / sk-..."
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
              />
            </div>
            <p className="field-note">
              Keys are passed securely to your local FastAPI backend and never stored on third-party servers.
            </p>
          </div>

          <div className="rag-hyperparams-card">
            <h4>Active RAG Hyperparameters (Section 6.2 & 6.4)</h4>
            <div className="hyperparam-grid">
              <div className="param-item">
                <span className="param-title">Embedding Model</span>
                <span className="param-val">sentence-transformers/all-MiniLM-L6-v2</span>
              </div>
              <div className="param-item">
                <span className="param-title">Vector Index</span>
                <span className="param-val">FAISS IndexFlatIP (Cosine Similarity)</span>
              </div>
              <div className="param-item">
                <span className="param-title">Chunk Size / Overlap</span>
                <span className="param-val">500 chars / 100 chars (Sliding Window)</span>
              </div>
              <div className="param-item">
                <span className="param-title">Top-K Retrieval</span>
                <span className="param-val">4 Most Relevant Chunks</span>
              </div>
              <div className="param-item">
                <span className="param-title">Similarity Threshold</span>
                <span className="param-val">0.28 (Out-of-Scope Cutoff)</span>
              </div>
            </div>
          </div>

          <div className="settings-actions">
            <button type="button" className="btn-secondary" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn-primary">
              {isSaved ? (
                <>
                  <Check size={16} /> Saved!
                </>
              ) : (
                "Save Configuration"
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
