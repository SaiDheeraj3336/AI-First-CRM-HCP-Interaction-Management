import { useState } from "react";
import InteractionForm from "./components/Interactionform";
import ChatAssistance from "./components/ChatAssistance";
import "./App.css";

function App() {
  // Stores interaction data extracted by the AI assistant
  const [extractedInteraction, setExtractedInteraction] = useState(null);

  // Receives extracted interaction data from ChatAssistance
  const handleInteractionExtracted = (interactionData) => {
    console.log("Extracted interaction received in App:", interactionData);

    setExtractedInteraction(interactionData);
  };

  return (
    <div className="app-container">

      <header className="app-header">
        <h1>AI-First CRM</h1>
        <p>Healthcare Professional Interaction Management</p>
      </header>

      <main className="crm-layout">

        <section className="form-section">
          <InteractionForm
            extractedInteraction={extractedInteraction}
          />
        </section>

        <aside className="chat-section">
          <ChatAssistance
            onInteractionExtracted={handleInteractionExtracted}
          />
        </aside>

      </main>

    </div>
  );
}

export default App;