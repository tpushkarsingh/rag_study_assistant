// src/auth.js
import React, { useState, useEffect } from "react";
import Login from "./login";

const App = () => {
  const [file, setFile] = useState(null);
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [uploadMessage, setUploadMessage] = useState("");
  const [sessionId, setSessionId] = useState(null);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [chatError, setChatError] = useState("");

  // 🧠 Helper: auto logout on token expiry
  const handleAuthError = (resp) => {
    if (resp.status === 401) {
      logout();
      alert("Your session has expired. Please log in again.");
      return true;
    }
    return false;
  };

  // 🚪 Logout
  const logout = () => {
    localStorage.removeItem("token");
    setIsLoggedIn(false);
    setMessages([]);
    setSessionId(null);
    setFile(null);
    setUploadMessage("");
    setChatError("");
  };

  // 🧠 Fetch previous session messages
  const fetchSessionDetails = async (sid) => {
    const token = localStorage.getItem("token");
    try {
      const resp = await fetch(`http://localhost:8000/auth/session/${sid}`, {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (handleAuthError(resp)) return;

      if (resp.status === 404) {
        console.warn("Session not found, clearing local storage.");
        localStorage.removeItem("session_id");
        return;
      }
      if (!resp.ok) return;
      const data = await resp.json();
      const restored = data.messages.map((msg) => ({
        sender: msg.role === "user" ? "user" : "bot",
        text: msg.content,
      }));
      setMessages(restored);
    } catch (err) {
      console.error("❌ Failed to load session:", err);
    }
  };

  // 🔐 Verify token on load
  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token) return;

    // const verifyToken = async () => {
    //   try {
    //     const resp = await fetch("http://localhost:8000/auth/verify-token", {
    //       headers: { Authorization: `Bearer ${token}` },
    //     });
    //     if (resp.ok) setIsLoggedIn(true);
    //     else logout();
    //   } catch {
    //     logout();
    //   }
    // };
    // verifyToken();
  }, []);

  // 🧾 Restore session if exists
  useEffect(() => {
    if (isLoggedIn) {
      const savedSessionId = localStorage.getItem("session_id");
      if (savedSessionId) {
        setSessionId(savedSessionId);
        fetchSessionDetails(savedSessionId);
      }
    }
  }, [isLoggedIn]);

  // 📤 File Upload
  const handleFileChange = (e) => setFile(e.target.files[0]);
  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    setUploadMessage("Processing your PDF...");
    const token = localStorage.getItem("token");
    try {
      let sid = sessionId;
      if (!sid) {
        const sessionResp = await fetch("http://localhost:8000/auth/start-session", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({}),
        });
        if (handleAuthError(sessionResp)) return;

        const data = await sessionResp.json();
        sid = data.session_id;
        if (!sid) throw new Error("Failed to get session_id from backend");
        setSessionId(sid);
        localStorage.setItem("session_id", sid);
      }

      const formData = new FormData();
      formData.append("file", file);
      formData.append("session_id", sid);

      const uploadResp = await fetch("http://localhost:8000/api/v1/notes/upload-pdf", {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
        body: formData,
      });

      if (handleAuthError(uploadResp)) return;

      const result = await uploadResp.json();
      if (uploadResp.ok) {
        setUploadMessage("✅ PDF processed successfully!");
        setMessages([]);
      } else {
        setUploadMessage(`❌ Error: ${result.detail}`);
      }
    } catch (err) {
      console.error(err);
      setUploadMessage("⚠️ Upload failed. Try again.");
    } finally {
      setLoading(false);
    }
  };

  const clearChat = () => {
    setMessages([]);
    setChatError("");
  }

  // 💬 Chat Handling
  const handleChat = async () => {
    if (!question.trim()) return;
    if (!sessionId) {
      setChatError("Please upload a PDF first to start a session!");
      setTimeout(() => setChatError(""), 3000);
      return;
    }

    const token = localStorage.getItem("token");
    const userMsg = { sender: "user", text: question };
    setMessages((prev) => [...prev, userMsg]);
    setQuestion("");
    setLoading(true);
    try {
      const resp = await fetch("http://localhost:8000/api/v1/qna/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ query: question, session_id: sessionId }),
      });
      if (handleAuthError(resp)) return;

      const data = await resp.json();
      const botMsg = { sender: "bot", text: data.answer || "No response." };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      console.error(err);
      setMessages((prev) => [...prev, { sender: "bot", text: "⚠️ Error occurred." }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !loading) handleChat();
  };

  // 🔑 If not logged in, show login page
  if (!isLoggedIn) {
    return (
      <Login
        onLoginSuccess={(token) => {
          localStorage.setItem("token", token);
          setIsLoggedIn(true);
        }}
      />
    );
  }

  // 🎨 Main Chat UI
  return (
    <div style={{ padding: "20px", maxWidth: "800px", margin: "auto" }}>
      <button onClick={logout} style={{ float: "right" }}>
        Logout
      </button>
      <h1>AI Study Assistant 📚</h1>

      {/* Upload Section */}
      <div style={{ marginBottom: "20px" }}>
        <input type="file" accept=".pdf" onChange={handleFileChange} />
        <button
          onClick={handleUpload}
          disabled={loading || !file}
          style={{ marginLeft: "10px" }}
        >
          Upload PDF
        </button>
        <p>{uploadMessage}</p>
      </div>

      {/* Chat Window */}
      <div
        style={{
          border: "1px solid #ccc",
          borderRadius: "8px",
          padding: "10px",
          height: "400px",
          overflowY: "scroll",
          marginBottom: "20px",
        }}
      >
        {messages.map((msg, i) => (
          <div
            key={i}
            style={{
              textAlign: msg.sender === "user" ? "right" : "left",
              marginBottom: "10px",
            }}
          >
            <span
              style={{
                backgroundColor: msg.sender === "user" ? "#dcf8c6" : "#f1f1f1",
                padding: "8px 12px",
                borderRadius: "18px",
                display: "inline-block",
              }}
            >
              {msg.text}
            </span>
          </div>
        ))}
      </div>

      {/* Chat Input */}
      <div style={{ display: "flex" }}>
        <input
          type="text"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask a question..."
          style={{
            flexGrow: 1,
            padding: "10px",
            borderRadius: "4px",
            border: "1px solid #ccc",
          }}
          disabled={loading}
        />
        <button
          onClick={handleChat}
          disabled={loading}
          style={{ marginLeft: "10px", padding: "10px 20px" }}
        >
          Send
        </button>
        <button
          onClick={clearChat}
          disabled={loading}
          style={{ marginLeft: "10px", padding: "10px 20px" }}
        >
          Clear
        </button>

      </div>

      {chatError && <p style={{ color: "red", marginTop: "10px" }}>{chatError}</p>}
    </div>
  );
};

export default App;
