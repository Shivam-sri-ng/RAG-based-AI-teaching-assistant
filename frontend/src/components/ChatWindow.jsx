import React, { useEffect, useRef } from "react";
import { User, Bot, AlertTriangle, CheckCircle, Sparkles, CornerDownRight } from "lucide-react";
import CitationCard from "./CitationCard";

export default function ChatWindow({ messages, isLoading, onSelectQuestion }) {
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const renderContent = (content) => {
    // Basic Markdown formatting helper for bolding, lists, and headings
    const lines = content.split("\n");
    return lines.map((line, index) => {
      if (line.startsWith("### ")) {
        return <h4 key={index} className="chat-heading">{line.replace("### ", "")}</h4>;
      }
      if (line.startsWith("## ")) {
        return <h3 key={index} className="chat-heading">{line.replace("## ", "")}</h3>;
      }
      if (line.startsWith("- ") || line.startsWith("* ")) {
        return (
          <li key={index} className="chat-bullet">
            {formatBold(line.substring(2))}
          </li>
        );
      }
      if (/^\d+\.\s/.test(line)) {
        return (
          <li key={index} className="chat-numbered">
            {formatBold(line.replace(/^\d+\.\s/, ""))}
          </li>
        );
      }
      if (!line.trim()) {
        return <div key={index} className="chat-empty-line" />;
      }
      return <p key={index} className="chat-para">{formatBold(line)}</p>;
    });
  };

  const formatBold = (text) => {
    const parts = text.split(/(\*\*.*?\*\*)/g);
    return parts.map((part, i) => {
      if (part.startsWith("**") && part.endsWith("**")) {
        return <strong key={i}>{part.slice(2, -2)}</strong>;
      }
      return part;
    });
  };

  return (
    <div className="chat-window-container">
      {messages.length === 0 ? (
        <div className="chat-welcome-hero">
          <div className="welcome-avatar-container">
            <Bot size={44} className="welcome-bot-icon" />
            <div className="welcome-pulse"></div>
          </div>
          <h2 className="welcome-title">Welcome to your AI Teaching Assistant!</h2>
          <p className="welcome-desc">
            I am your dedicated academic learning companion grounded strictly in your uploaded course materials.
            Ask me doubts, request concept explanations, or clarify syllabus topics with exact page-level citations.
          </p>

          <div className="welcome-features-grid">
            <div className="feature-pill">
              <CheckCircle size={16} className="feature-icon green" />
              <span>Grounded in Lecture Notes</span>
            </div>
            <div className="feature-pill">
              <CheckCircle size={16} className="feature-icon green" />
              <span>Verifiable Page Citations</span>
            </div>
            <div className="feature-pill">
              <CheckCircle size={16} className="feature-icon green" />
              <span>Contextual Follow-Up Q&A</span>
            </div>
            <div className="feature-pill">
              <CheckCircle size={16} className="feature-icon green" />
              <span>Zero-Hallucination Safe</span>
            </div>
          </div>

          <div className="quick-start-box">
            <span className="quick-start-label">Try asking a course question to test:</span>
            <div className="quick-start-buttons">
              <button
                className="quick-btn"
                onClick={() => onSelectQuestion("What are the primary process states in an OS?")}
              >
                "What are the primary process states in an OS?"
              </button>
              <button
                className="quick-btn"
                onClick={() => onSelectQuestion("What is a critical section and what are its 3 requirements?")}
              >
                "What is a critical section and what are its 3 requirements?"
              </button>
              <button
                className="quick-btn"
                onClick={() => onSelectQuestion("Explain Round Robin CPU scheduling.")}
              >
                "Explain Round Robin CPU scheduling."
              </button>
            </div>
          </div>
        </div>
      ) : (
        <div className="messages-stream">
          {messages.map((msg, index) => {
            const isUser = msg.role === "user";
            const isOutOfScope = msg.is_out_of_scope;

            return (
              <div key={index} className={`message-row ${isUser ? "user-row" : "assistant-row"}`}>
                <div className="message-avatar">
                  {isUser ? <User size={20} /> : <Bot size={20} />}
                </div>

                <div className="message-content-wrapper">
                  <div className="message-header-meta">
                    <span className="sender-name">{isUser ? "Student" : "AI Teaching Assistant"}</span>
                    {!isUser && (
                      <span className={`grounding-badge ${isOutOfScope ? "badge-out-of-scope" : "badge-grounded"}`}>
                        {isOutOfScope ? (
                          <>
                            <AlertTriangle size={12} /> Out-of-Scope (TC06)
                          </>
                        ) : (
                          <>
                            <CheckCircle size={12} /> Grounded in Material (FR07)
                          </>
                        )}
                      </span>
                    )}
                  </div>

                  <div className={`message-bubble ${isUser ? "user-bubble" : "assistant-bubble"} ${isOutOfScope ? "out-of-scope-bubble" : ""}`}>
                    {renderContent(msg.content)}
                  </div>

                  {/* Expandable Citations (FR08, 9.3) */}
                  {!isUser && msg.sources && msg.sources.length > 0 && (
                    <CitationCard sources={msg.sources} />
                  )}
                </div>
              </div>
            );
          })}

          {isLoading && (
            <div className="message-row assistant-row">
              <div className="message-avatar">
                <Bot size={20} />
              </div>
              <div className="message-content-wrapper">
                <div className="typing-indicator-bubble">
                  <span className="typing-dot"></span>
                  <span className="typing-dot"></span>
                  <span className="typing-dot"></span>
                  <span className="typing-text">Retrieving relevant chunks & formulating grounded explanation...</span>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      )}
    </div>
  );
}
