import { useState } from "react";
import { askQuestion } from "../api";

export default function Chat() {
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    const text = question.trim();
    if (!text || loading) return;

    setQuestion("");
    setMessages((current) => [...current, { role: "user", text }]);
    setLoading(true);
    try {
      const result = await askQuestion(text);
      setMessages((current) => [...current, { role: "assistant", text: result.answer, citations: result.citations }]);
    } catch (e) {
      setMessages((current) => [...current, { role: "error", text: e.message }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="chat">
      <div className="messages">
        {messages.length === 0 && (
          <p className="muted">Upload documents and ask a question about their content.</p>
        )}
        {messages.map((message, i) => <Message key={i} message={message} />)}
        {loading && <p className="muted">Searching the documents...</p>}
      </div>
      <form className="question-form" onSubmit={handleSubmit}>
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Ask a question about your documents..."
          disabled={loading}
        />
        <button type="submit" disabled={loading || !question.trim()}>Ask</button>
      </form>
    </main>
  );
}

function Message({ message }) {
  return (
    <div className={`message ${message.role}`}>
      <p>{message.text}</p>
      {message.citations?.map((citation, i) => (
        <blockquote key={i} className="citation">
          <p>"{citation.quote}"</p>
          <cite>{citation.document}, page {citation.page}</cite>
        </blockquote>
      ))}
    </div>
  );
}