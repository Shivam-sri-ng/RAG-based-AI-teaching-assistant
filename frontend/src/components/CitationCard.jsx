import React, { useState } from "react";
import { BookMarked, ChevronDown, ChevronUp, ExternalLink, Percent } from "lucide-react";

export default function CitationCard({ sources }) {
  const [isExpanded, setIsExpanded] = useState(true);

  if (!sources || sources.length === 0) return null;

  return (
    <div className="citations-container">
      <div className="citations-header" onClick={() => setIsExpanded(!isExpanded)}>
        <div className="citations-title-group">
          <BookMarked size={16} className="citation-icon" />
          <span className="citations-title">
            Grounding Sources & Citations ({sources.length} passage{sources.length > 1 ? "s" : ""})
          </span>
        </div>
        <button className="citation-toggle-btn" aria-label="Toggle citations">
          {isExpanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </button>
      </div>

      {isExpanded && (
        <div className="citations-grid">
          {sources.map((source, idx) => (
            <div key={idx} className="citation-chip-card">
              <div className="citation-card-header">
                <div className="citation-doc-info">
                  <span className="source-index">#{idx + 1}</span>
                  <strong className="source-doc-name" title={source.document_name}>
                    {source.document_name}
                  </strong>
                </div>
                <div className="citation-meta-tags">
                  <span className="citation-page-badge">Page {source.page_number}</span>
                  <span className="citation-score-badge" title="Cosine Similarity Score">
                    {(source.score * 100).toFixed(1)}% match
                  </span>
                </div>
              </div>
              <div className="citation-snippet">
                "{source.snippet}"
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
