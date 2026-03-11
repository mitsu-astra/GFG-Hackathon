import React, { useState, useRef, useEffect } from "react";
import "./ChatInterface.css";

export default function ChatInterface({ messages, onSend, loading }) {
  const [input, setInput] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const handleSubmit = (e) => {
    e.preventDefault();
    const q = input.trim();
    if (!q || loading) return;
    setInput("");
    onSend(q);
  };

  return (
    <div className="chat-panel">
      {/* Messages */}
      <div className="chat-messages">
        {messages.length === 0 && (
          <div style={{ textAlign: "center", color: "#94a3b8", marginTop: 40 }}>
            <p style={{ fontSize: 28, marginBottom: 8 }}>💬</p>
            <p style={{ fontSize: 14 }}>Your conversation will appear here</p>
          </div>
        )}

        {messages.map((msg, i) => (
          <ChatMessage key={i} msg={msg} />
        ))}

        {loading && (
          <div className="chat-msg assistant">
            <div className="msg-avatar">🤖</div>
            <div className="msg-body">
              <div className="loading-dots">
                <span />
                <span />
                <span />
              </div>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <form className="chat-input-bar" onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Ask a question about your data…"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
        />
        <button className="send-btn" type="submit" disabled={loading || !input.trim()}>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <line x1="22" y1="2" x2="11" y2="13" />
            <polygon points="22 2 15 22 11 13 2 9 22 2" />
          </svg>
        </button>
      </form>
    </div>
  );
}

/* ───── Single Message ───── */
function ChatMessage({ msg }) {
  const [showSql, setShowSql] = useState(false);
  const isUser = msg.role === "user";

  return (
    <div className={`chat-msg ${msg.role}`}>
      <div className="msg-avatar">{isUser ? "👤" : "🤖"}</div>
      <div className="msg-body">
        <div className="msg-bubble">{msg.content}</div>

        {msg.sql && (
          <div className="msg-sql">
            <button className="sql-toggle" onClick={() => setShowSql(!showSql)}>
              {showSql ? "▾ Hide SQL" : "▸ Show SQL"}
            </button>
            {showSql && <pre className="sql-code">{msg.sql}</pre>}
          </div>
        )}

        {msg.error && <div className="msg-error">⚠ {msg.error}</div>}
      </div>
    </div>
  );
}
