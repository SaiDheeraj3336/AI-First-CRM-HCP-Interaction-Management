import { useState } from "react";

function ChatAssistance({ onInteractionExtracted }) {
  const [message, setMessage] = useState("");
  const [response, setResponse] = useState("");
  const [loading, setLoading] = useState(false);

  // ===============================
  // AI LOG (Populate Form)
  // ===============================
  const handleAILog = async () => {
    if (!message.trim()) return;

    setLoading(true);
    setResponse("");

    try {
      const apiResponse = await fetch(
        "http://127.0.0.1:8000/interactions/extract",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            text: message,
          }),
        }
      );

      const data = await apiResponse.json();

      if (!apiResponse.ok) {
        alert("Extraction Error");
        return;
      }

      // Populate left form
      onInteractionExtracted(data);

      setResponse(
        "✅ Interaction extracted successfully.\n\nThe structured form has been populated. Please review the details and click Save Interaction."
      );

    } catch (error) {
      alert(error.message);

    } finally {
      setLoading(false);
    }
  };

  // ===============================
  // CRM CHAT
  // ===============================
  const handleSendMessage = async () => {
    if (!message.trim()) return;

    setLoading(true);
    setResponse("");

    try {
      const apiResponse = await fetch(
        "http://127.0.0.1:8000/agent/chat",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            message: message,
            thread_id: "frontend-conversation-1",
          }),
        }
      );

      const data = await apiResponse.json();

      if (!apiResponse.ok) {
        alert("Agent Error");
        return;
      }

      setResponse(data.response);

    } catch (error) {
      alert(error.message);

    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chat-assistance">

      <h2>🤖 AI Assistant</h2>

      <div className="chat-box">

        <div className="chat-info">
          Describe an HCP interaction to automatically populate
          the structured form, or ask questions about CRM data.
        </div>

        <textarea
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder={`Examples:

Met Dr. Riya Raju today and discussed chest pain...

OR

Show me all pending follow-ups.`}
        />

        <div
          style={{
            display: "flex",
            gap: "10px",
            marginTop: "10px",
          }}
        >

          <button
            className="chat-btn"
            onClick={handleAILog}
            disabled={loading}
          >
            {loading ? "Processing..." : "AI Log"}
          </button>

          <button
            className="chat-btn"
            onClick={handleSendMessage}
            disabled={loading}
          >
            {loading ? "Processing..." : "Send Message"}
          </button>

        </div>

        <div className="agent-response">

          <h3>AI Response</h3>

          <div className="response-box">
            {response ||
              "Responses from the AI Assistant will appear here."}
          </div>

        </div>

      </div>

    </div>
  );
}

export default ChatAssistance;