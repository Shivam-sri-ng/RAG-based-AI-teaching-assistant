const API_BASE = "http://localhost:8000/api";

export async function checkHealth() {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error("Backend service offline");
  return res.json();
}

export async function fetchDocuments() {
  const res = await fetch(`${API_BASE}/documents`);
  if (!res.ok) throw new Error("Failed to fetch documents");
  return res.json();
}

export async function uploadDocument(file) {
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch(`${API_BASE}/documents/upload`, {
    method: "POST",
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Upload failed" }));
    throw new Error(err.detail || "Upload failed");
  }
  return res.json();
}

export async function deleteDocument(docId) {
  const res = await fetch(`${API_BASE}/documents/${docId}`, {
    method: "DELETE",
  });
  if (!res.ok) throw new Error("Failed to delete document");
  return res.json();
}

export async function sendChatMessage({ question, sessionId, apiKey, provider }) {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question,
      session_id: sessionId || undefined,
      api_key: apiKey || undefined,
      provider: provider || "auto",
    }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Chat request failed" }));
    throw new Error(err.detail || "Chat request failed");
  }
  return res.json();
}

export async function fetchChatHistory(sessionId) {
  if (!sessionId) return [];
  const res = await fetch(`${API_BASE}/chat/${sessionId}`);
  if (!res.ok) return [];
  return res.json();
}

export async function clearChatHistory(sessionId) {
  if (!sessionId) return;
  const res = await fetch(`${API_BASE}/chat/${sessionId}`, {
    method: "DELETE",
  });
  if (!res.ok) throw new Error("Failed to clear chat");
  return res.json();
}
