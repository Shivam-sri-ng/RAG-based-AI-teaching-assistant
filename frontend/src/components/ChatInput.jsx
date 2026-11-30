import React, { useState, useRef, useEffect } from "react";
import { Send, Trash2, HelpCircle, CornerDownLeft } from "lucide-react";

export default function ChatInput({ onSendMessage, onClearChat, isLoading, prefillPrompt }) {
  const [input, setInput] = useState("");
  const textareaRef = useRef(null);

  useEffect(() => {
    if (prefillPrompt) {
      setInput(prefillPrompt);
      if (textareaRef.current) {
        textareaRef.current.focus();
      }
    }
  }, [prefillPrompt]);

  const handleSubmit = (e) => {
    if (e) e.preventDefault();
    const trimmed = input.trim();
    if (!trimmed) {
      // Test Case TC08: Empty query
      alert("Please enter a question or doubt before submitting (Test Case TC08).");
      return;
    }
    onSendMessage(trimmed);
    setInput("");
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <footer className="chat-input-footer">
      <form onSubmit={handleSubmit} className="input-form">
        <div className="input-box-wrapper">
          <textarea
            ref={textareaRef}
            rows={2}
            className="chat-textarea"
            placeholder="Type your question or academic doubt here (Press Enter to send)..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={isLoading}
          />
          <div className="input-actions">
            <button
              type="button"
              className="action-btn-secondary"
              title="Clear chat history (TC10)"
              onClick={onClearChat}
              disabled={isLoading}
            >
              <Trash2 size={16} />
              <span>Clear Chat</span>
            </button>
            <button
              type="submit"
              className="action-btn-primary"
              disabled={isLoading || !input.trim()}
              title="Submit question (FR05)"
            >
              <span>Ask Assistant</span>
              <Send size={15} />
            </button>
          </div>
        </div>
      </form>
      <div className="input-footer-note">
        <span>💡 Grounded strictly in uploaded course material. Source references with page numbers are provided for verification.</span>
      </div>
    </footer>
  );
}
