import React, { useState, useEffect, useCallback } from "react";
import "./App.css";
import ChatInterface from "./components/ChatInterface";
import DashboardPanel from "./components/DashboardPanel";
import FileUpload from "./components/FileUpload";
import * as api from "./services/api";

const SAMPLE_QUERIES = [
  "Show me total revenue by category",
  "Monthly revenue trend for 2024",
  "Top 5 products by profit",
  "Compare revenue across regions as a pie chart",
  "Which sub-categories have negative or low profit?",
];

export default function App() {
  const [messages, setMessages] = useState([]);
  const [charts, setCharts] = useState([]);
  const [tables, setTables] = useState([]);
  const [loading, setLoading] = useState(false);
  const [history, setHistory] = useState([]);

  const fetchTables = useCallback(async () => {
    try {
      const res = await api.getTables();
      setTables(res.tables || []);
    } catch {
      /* server may not be running yet */
    }
  }, []);

  useEffect(() => {
    fetchTables();
  }, [fetchTables]);

  /* ---- Ask a question ---- */
  const handleQuery = useCallback(
    async (question) => {
      setLoading(true);
      setMessages((prev) => [...prev, { role: "user", content: question }]);

      try {
        const res = await api.queryData(question, history);

        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content: res.answer,
            sql: res.sql_query,
            error: res.error || null,
          },
        ]);

        if (res.charts?.length) setCharts(res.charts);

        setHistory((prev) => [
          ...prev,
          { role: "user", content: question },
          { role: "model", content: res.answer },
        ]);
      } catch (err) {
        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content: "Something went wrong. Is the backend running?",
            error: err.message,
          },
        ]);
      }
      setLoading(false);
    },
    [history]
  );

  /* ---- Upload CSV ---- */
  const handleUpload = useCallback(
    async (file) => {
      try {
        const res = await api.uploadCSV(file);
        await fetchTables();
        setMessages((prev) => [
          ...prev,
          { role: "assistant", content: `✅ ${res.message}` },
        ]);
      } catch (err) {
        setMessages((prev) => [
          ...prev,
          { role: "assistant", content: `Upload failed: ${err.message}`, error: err.message },
        ]);
      }
    },
    [fetchTables]
  );

  return (
    <div className="app">
      {/* ─── Header ─── */}
      <header className="app-header">
        <div className="app-header-left">
          <span className="app-logo">📊</span>
          <h1>
            Insight<span>Chat</span>
          </h1>
        </div>
        <div className="header-actions">
          <FileUpload onUpload={handleUpload} />
          <div className="tables-badge">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <rect x="3" y="3" width="7" height="7" rx="1" />
              <rect x="14" y="3" width="7" height="7" rx="1" />
              <rect x="3" y="14" width="7" height="7" rx="1" />
              <rect x="14" y="14" width="7" height="7" rx="1" />
            </svg>
            {tables.length} table{tables.length !== 1 && "s"}
          </div>
        </div>
      </header>

      {/* ─── Body ─── */}
      <div className="app-body">
        <ChatInterface
          messages={messages}
          onSend={handleQuery}
          loading={loading}
        />
        {charts.length === 0 ? (
          <div className="welcome-overlay">
            <div className="welcome-icon">💡</div>
            <h2>Ask anything about your data</h2>
            <p>
              Type a question in plain English and get instant charts, tables,
              and insights — no SQL required.
            </p>
            <div className="welcome-queries">
              {SAMPLE_QUERIES.map((q) => (
                <button
                  key={q}
                  className="welcome-chip"
                  onClick={() => handleQuery(q)}
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <DashboardPanel charts={charts} />
        )}
      </div>
    </div>
  );
}
