import { useState } from "react";

const API = "http://localhost:8000";

const SUGGESTIONS = [
  "RELIANCE ka technical analysis karo",
  "TCS aur INFY mein se better kaunsa hai?",
  "HDFCBANK, SBIN, AXISBANK screen karo",
  "TITAN ki latest news kya hai?",
  "WIPRO ka RSI aur Stage batao",
];

const TOOL_COLORS = {
  get_stock_price        : "#00ff88",
  get_technical_analysis : "#ff6600",
  get_stock_news         : "#00aaff",
  screen_stocks          : "#ffaa00",
};

function ToolBadge({ name }) {
  const color = TOOL_COLORS[name] || "#888";
  return (
    <span style={{
      background   : `${color}15`,
      border       : `1px solid ${color}44`,
      color,
      padding      : "3px 8px",
      fontSize     : "9px",
      letterSpacing: "1px",
      fontFamily   : "inherit",
    }}>
      {name.replace(/_/g, " ").toUpperCase()}
    </span>
  );
}

function Message({ msg }) {
  if (msg.role === "user") {
    return (
      <div style={{
        display       : "flex",
        justifyContent: "flex-end",
        marginBottom  : "20px",
      }}>
        <div style={{
          background: "#1a1100",
          border    : "1px solid #ff660033",
          borderRight: "3px solid #ff6600",
          padding   : "12px 16px",
          maxWidth  : "70%",
          fontSize  : "13px",
          color     : "#ddd",
          lineHeight: "1.6",
        }}>
          <div style={{ fontSize: "9px", color: "#ff6600", letterSpacing: "2px", marginBottom: "6px" }}>
            YOU
          </div>
          {msg.content}
        </div>
      </div>
    );
  }

  return (
    <div style={{ marginBottom: "24px" }}>
      <div style={{
        background: "#0d0d0d",
        border    : "1px solid #1e1e1e",
        borderLeft: "3px solid #00ff88",
        padding   : "16px 20px",
      }}>
        {/* Agent header */}
        <div style={{
          display      : "flex",
          alignItems   : "center",
          gap          : "12px",
          marginBottom : "12px",
          paddingBottom: "10px",
          borderBottom : "1px solid #111",
        }}>
          <span style={{ fontSize: "9px", color: "#00ff88", letterSpacing: "2px" }}>
            AGENT
          </span>
          <div style={{ display: "flex", gap: "6px", flexWrap: "wrap" }}>
            {msg.tools_used?.map(t => <ToolBadge key={t} name={t} />)}
          </div>
          <span style={{ marginLeft: "auto", fontSize: "9px", color: "#333" }}>
            {msg.steps} steps
          </span>
        </div>

        {/* Answer */}
        <div style={{
          color     : "#bbb",
          fontSize  : "13px",
          lineHeight: "1.9",
          whiteSpace: "pre-wrap",
          fontFamily: "inherit",
        }}>
          {msg.content}
        </div>
      </div>
    </div>
  );
}

export default function App() {
  const [query, setQuery]     = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading]   = useState(false);
  const [error, setError]       = useState("");

  const handleSend = async (q) => {
    const text = q || query;
    if (!text.trim() || loading) return;

    setQuery("");
    setError("");
    setMessages(prev => [...prev, { role: "user", content: text }]);
    setLoading(true);

    try {
      const res = await fetch(`${API}/chat`, {
        method : "POST",
        headers: { "Content-Type": "application/json" },
        body   : JSON.stringify({ query: text }),
      });

      if (!res.ok) throw new Error("Server error");
      const data = await res.json();

      setMessages(prev => [...prev, {
        role      : "agent",
        content   : data.answer,
        tools_used: data.tools_used || [],
        steps     : data.steps || 0,
      }]);

    } catch {
      setError("Backend se connect nahi hua. Server chal raha hai?");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      minHeight : "100vh",
      background: "#060606",
      color     : "#ccc",
      fontFamily: "'Courier New', Consolas, monospace",
      display   : "flex",
      flexDirection: "column",
    }}>

      {/* Top Bar */}
      <div style={{
        background  : "#0a0a0a",
        borderBottom: "1px solid #ff6600",
        padding     : "10px 24px",
        display     : "flex",
        alignItems  : "center",
        justifyContent: "space-between",
        flexShrink  : 0,
      }}>
        <div style={{ display: "flex", gap: "16px", alignItems: "center" }}>
          <span style={{ color: "#ff6600", fontWeight: "bold", fontSize: "13px", letterSpacing: "4px" }}>
            MCP·AGENT
          </span>
          <span style={{ color: "#2a2a2a" }}>|</span>
          <span style={{ color: "#444", fontSize: "10px", letterSpacing: "2px" }}>
            LIVE STOCK ANALYSIS
          </span>
        </div>
        <div style={{ display: "flex", gap: "16px", fontSize: "10px" }}>
          <span style={{ color: "#333" }}>llama3.2</span>
          <span style={{ color: "#2a2a2a" }}>|</span>
          <span style={{ color: "#333" }}>yfinance + gnews</span>
          <span style={{ color: "#2a2a2a" }}>|</span>
          <span style={{ color: loading ? "#ffaa00" : "#00ff88" }}>
            ● {loading ? "THINKING" : "READY"}
          </span>
        </div>
      </div>

      {/* Main content */}
      <div style={{ flex: 1, display: "flex", flexDirection: "column", maxWidth: "900px", width: "100%", margin: "0 auto", padding: "24px", gap: "0" }}>

        {/* Empty state */}
        {messages.length === 0 && !loading && (
          <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: "32px" }}>
            <div style={{ textAlign: "center" }}>
              <div style={{ fontSize: "11px", color: "#ff6600", letterSpacing: "5px", marginBottom: "12px" }}>
                AGENT + MCP TOOLS
              </div>
              <h1 style={{ fontSize: "28px", color: "#fff", fontWeight: "bold", marginBottom: "8px" }}>
                Live Stock Analysis
              </h1>
              <p style={{ color: "#2a2a2a", fontSize: "12px" }}>
                Agent reasons with live yfinance data + real gnews headlines
              </p>
            </div>

            {/* Suggestion chips */}
            <div style={{ display: "flex", flexDirection: "column", gap: "8px", width: "100%" }}>
              <div style={{ fontSize: "9px", color: "#333", letterSpacing: "3px", marginBottom: "4px", textAlign: "center" }}>
                TRY THESE
              </div>
              {SUGGESTIONS.map(s => (
                <button
                  key={s}
                  onClick={() => handleSend(s)}
                  style={{
                    background   : "#0a0a0a",
                    border       : "1px solid #1a1a1a",
                    borderLeft   : "2px solid #ff660033",
                    color        : "#555",
                    padding      : "10px 16px",
                    fontSize     : "12px",
                    cursor       : "pointer",
                    fontFamily   : "inherit",
                    textAlign    : "left",
                    transition   : "all 0.15s",
                  }}
                  onMouseEnter={e => {
                    e.target.style.borderLeftColor = "#ff6600";
                    e.target.style.color = "#ccc";
                  }}
                  onMouseLeave={e => {
                    e.target.style.borderLeftColor = "#ff660033";
                    e.target.style.color = "#555";
                  }}
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Messages */}
        {messages.length > 0 && (
          <div style={{ flex: 1, overflowY: "auto", paddingBottom: "16px" }}>
            {messages.map((msg, i) => <Message key={i} msg={msg} />)}

            {/* Loading */}
            {loading && (
              <div style={{
                background: "#0d0d0d",
                border    : "1px solid #1e1e1e",
                borderLeft: "3px solid #ff6600",
                padding   : "16px 20px",
                marginBottom: "24px",
              }}>
                <div style={{ fontSize: "9px", color: "#ff6600", letterSpacing: "2px", marginBottom: "10px" }}>
                  AGENT — THINKING
                </div>
                <div style={{ display: "flex", gap: "8px", alignItems: "center" }}>
                  {["Fetching data", "Analyzing", "Reasoning"].map((step, i) => (
                    <span key={i} style={{ fontSize: "11px", color: "#333" }}>
                      {step}
                      {i < 2 && <span style={{ color: "#1a1a1a", margin: "0 8px" }}>→</span>}
                    </span>
                  ))}
                  <span style={{ color: "#ff6600", marginLeft: "8px" }}>⋯</span>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Error */}
        {error && (
          <div style={{
            background: "#110000",
            border    : "1px solid #330000",
            borderLeft: "3px solid #ff4444",
            padding   : "12px 16px",
            color     : "#ff4444",
            fontSize  : "12px",
            marginBottom: "16px",
          }}>
            {error}
          </div>
        )}

        {/* Input */}
        <div style={{
          borderTop : "1px solid #111",
          paddingTop: "16px",
          flexShrink: 0,
        }}>
          {/* Quick suggestions when chat active */}
          {messages.length > 0 && (
            <div style={{ display: "flex", gap: "6px", flexWrap: "wrap", marginBottom: "10px" }}>
              {SUGGESTIONS.slice(0, 3).map(s => (
                <button
                  key={s}
                  onClick={() => handleSend(s)}
                  style={{
                    background   : "transparent",
                    border       : "1px solid #1a1a1a",
                    color        : "#333",
                    padding      : "4px 10px",
                    fontSize     : "10px",
                    cursor       : "pointer",
                    fontFamily   : "inherit",
                  }}
                  onMouseEnter={e => { e.target.style.borderColor = "#ff6600"; e.target.style.color = "#ff6600"; }}
                  onMouseLeave={e => { e.target.style.borderColor = "#1a1a1a"; e.target.style.color = "#333"; }}
                >
                  {s.length > 30 ? s.slice(0, 30) + "..." : s}
                </button>
              ))}
            </div>
          )}

          <div style={{ display: "flex", gap: "8px" }}>
            <input
              value={query}
              onChange={e => setQuery(e.target.value)}
              onKeyDown={e => e.key === "Enter" && handleSend()}
              placeholder="Stock analyze karo... e.g. RELIANCE ka analysis karo"
              style={{
                flex        : 1,
                background  : "#0a0a0a",
                border      : "1px solid #1a1a1a",
                borderBottom: "2px solid #ff6600",
                color       : "#e0e0e0",
                padding     : "12px 16px",
                fontSize    : "13px",
                fontFamily  : "inherit",
                outline     : "none",
              }}
            />
            <button
              onClick={() => handleSend()}
              disabled={loading || !query.trim()}
              style={{
                background   : loading ? "#111" : "#ff6600",
                color        : loading ? "#333" : "#000",
                border       : "none",
                padding      : "12px 24px",
                fontSize     : "10px",
                fontWeight   : "bold",
                letterSpacing: "2px",
                cursor       : loading ? "not-allowed" : "pointer",
                fontFamily   : "inherit",
              }}
            >
              {loading ? "..." : "SEND"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
