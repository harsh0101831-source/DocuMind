import { useState, useEffect } from "react";
import ReactMarkdown from "react-markdown";
import "./App.css";

const API = "http://127.0.0.1:8000";

function App() {
  const [question, setQuestion] = useState("");
  const [documents, setDocuments] = useState([]);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  // Load uploaded PDFs
  const fetchDocuments = async () => {
    try {
      const response = await fetch(`${API}/documents`);
      if (!response.ok) throw new Error("Could not load documents");

      const data = await response.json();
      setDocuments(data);
    } catch (error) {
      console.error(error);
    }
  };

  useEffect(() => {
    fetchDocuments();
  }, []);

  // Upload PDF
  const uploadPDF = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(`${API}/documents`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Upload failed");
      }

      await fetchDocuments();
      alert("PDF uploaded successfully!");
    } catch (error) {
      alert(error.message);
    }

    event.target.value = "";
  };

  // Delete PDF
  const deleteDocument = async (id) => {
    if (!window.confirm("Are you sure you want to delete this PDF?")) {
      return;
    }

    try {
      const response = await fetch(`${API}/documents/${id}`, {
        method: "DELETE",
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not delete document");
      }

      await fetchDocuments();
      alert("Document deleted successfully!");
    } catch (error) {
      alert(error.message);
    }
  };

  // Ask question
  const sendQuestion = async (event) => {
    event?.preventDefault();

    const userQuestion = question.trim();
    if (!userQuestion || loading) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", text: userQuestion },
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await fetch(`${API}/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question: userQuestion }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Chat request failed");
      }

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.answer || "No answer returned.",
          sources: data.sources || [],
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: error.message },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <aside className="sidebar">
        <h2>DocuMind</h2>

        <label className="upload-button">
          + Upload PDF
          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={uploadPDF}
            hidden
          />
        </label>

        <h3>Your Documents</h3>

        {documents.length === 0 ? (
          <p>No documents uploaded yet</p>
        ) : (
          documents.map((doc) => (
            <div className="document-item" key={doc.id}>
              <span>📄 {doc.filename}</span>

              <button
                className="delete-button"
                onClick={() => deleteDocument(doc.id)}
                title="Delete document"
              >
                Delete
              </button>
            </div>
          ))
        )}
      </aside>

      <main className="chat">
        <h1>Chat with your documents</h1>
        <p>Upload PDFs and ask questions about their content.</p>

        <div className="messages">
          {messages.map((msg, index) => (
            <div key={index} className={`message ${msg.role}`}>
              {msg.role === "assistant" ? (
                <div className="markdown-answer">
                  <ReactMarkdown>{msg.text}</ReactMarkdown>
                </div>
              ) : (
                <p>{msg.text}</p>
              )}

              {msg.sources?.map((source, i) => (
                <small key={i}>
                  {source.document || source.filename || "Document"}
                  {" — Page "}
                  {source.page ?? source.page_number ?? "N/A"}
                </small>
              ))}
            </div>
          ))}

          {loading && <p>DocuMind is generating an answer...</p>}
        </div>

        <form className="chat-box" onSubmit={sendQuestion}>
          <textarea
            placeholder="Ask something about your documents..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
          />

          <button type="submit" disabled={loading}>
            {loading ? "Thinking..." : "Send"}
          </button>
        </form>
      </main>
    </div>
  );
}

export default App;
