import React, { useState, useEffect } from "react";
import Header from "./components/Header";
import DocumentPanel from "./components/DocumentPanel";
import ChatWindow from "./components/ChatWindow";
import ChatInput from "./components/ChatInput";
import SystemSpecsModal from "./components/SystemSpecsModal";
import TestCasesModal from "./components/TestCasesModal";
import SettingsModal from "./components/SettingsModal";
import {
  checkHealth,
  fetchDocuments,
  sendChatMessage,
  fetchChatHistory,
  clearChatHistory,
} from "./api/client";

export default function App() {
  const [health, setHealth] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [sessionId, setSessionId] = useState("");
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [prefillPrompt, setPrefillPrompt] = useState("");
  const [activeModal, setActiveModal] = useState(null); // 'specs' | 'tests' | 'settings' | null

  const [config, setConfig] = useState(() => {
    const savedKey = localStorage.getItem("rag_api_key") || "";
    const savedProvider = localStorage.getItem("rag_provider") || "auto";
    return { apiKey: savedKey, provider: savedProvider };
  });

  // Initialize session and load data
  useEffect(() => {
    let sid = localStorage.getItem("rag_session_id");
    if (!sid) {
      sid = "session_" + Math.random().toString(36).substring(2, 10);
      localStorage.setItem("rag_session_id", sid);
    }
    setSessionId(sid);

    loadHealth();
    loadDocuments();
    loadHistory(sid);

    // Refresh health occasionally
    const interval = setInterval(loadHealth, 10000);
    return () => clearInterval(interval);
  }, []);

  const loadHealth = async () => {
    try {
      const data = await checkHealth();
      setHealth(data);
    } catch (e) {
      console.warn("Backend not reached yet:", e.message);
    }
  };

  const loadDocuments = async () => {
    try {
      const docs = await fetchDocuments();
      setDocuments(docs);
      loadHealth();
    } catch (e) {
      console.warn("Error loading documents:", e.message);
    }
  };

  const loadHistory = async (sid) => {
    try {
      const history = await fetchChatHistory(sid);
      if (history && history.length > 0) {
        setMessages(history);
      }
    } catch (e) {
      console.warn("Error fetching history:", e.message);
    }
  };

  const handleSendMessage = async (question) => {
    const userMessage = {
      role: "user",
      content: question,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const res = await sendChatMessage({
        question,
        sessionId,
        apiKey: config.apiKey,
        provider: config.provider,
      });

      const assistantMessage = {
        role: "assistant",
        content: res.answer,
        sources: res.sources,
        is_out_of_scope: res.is_out_of_scope,
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      const errorMessage = {
        role: "assistant",
        content: `Error: ${err.message || "Failed to receive answer from backend."}`,
        is_out_of_scope: true,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
      setPrefillPrompt("");
    }
  };

  const handleClearChat = async () => {
    if (!window.confirm("Are you sure you want to clear conversation history (TC10)?")) {
      return;
    }
    try {
      await clearChatHistory(sessionId);
      setMessages([]);
      // Start fresh session ID
      const newSid = "session_" + Math.random().toString(36).substring(2, 10);
      localStorage.setItem("rag_session_id", newSid);
      setSessionId(newSid);
    } catch (err) {
      alert("Error clearing history: " + err.message);
    }
  };

  const handleSaveConfig = (newConfig) => {
    setConfig(newConfig);
    localStorage.setItem("rag_api_key", newConfig.apiKey);
    localStorage.setItem("rag_provider", newConfig.provider);
  };

  const handleSelectQuestion = (q) => {
    setPrefillPrompt(q);
  };

  return (
    <div className="rag-app-root">
      <Header
        health={health}
        onOpenSpecs={() => setActiveModal("specs")}
        onOpenTests={() => setActiveModal("tests")}
        onOpenSettings={() => setActiveModal("settings")}
      />

      <main className="app-body">
        <DocumentPanel
          documents={documents}
          onDocumentsChange={loadDocuments}
          onSelectQuestion={handleSelectQuestion}
        />

        <section className="chat-section">
          <ChatWindow
            messages={messages}
            isLoading={isLoading}
            onSelectQuestion={handleSelectQuestion}
          />

          <ChatInput
            onSendMessage={handleSendMessage}
            onClearChat={handleClearChat}
            isLoading={isLoading}
            prefillPrompt={prefillPrompt}
          />
        </section>
      </main>

      {/* Modals */}
      {activeModal === "specs" && (
        <SystemSpecsModal onClose={() => setActiveModal(null)} />
      )}
      {activeModal === "tests" && (
        <TestCasesModal onClose={() => setActiveModal(null)} />
      )}
      {activeModal === "settings" && (
        <SettingsModal
          config={config}
          onSaveConfig={handleSaveConfig}
          onClose={() => setActiveModal(null)}
        />
      )}
    </div>
  );
}
