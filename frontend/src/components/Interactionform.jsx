import { useEffect, useState } from "react";

function InteractionForm({ extractedInteraction }) {
  const [formData, setFormData] = useState({
    hcp_name: "",
    interaction_type: "",
    interaction_date: "",
    topics_discussed: "",
    notes: "",
    follow_up_required: false,
    follow_up_date: "",
  });

  const [aiResult, setAiResult] = useState(null);

  // Natural language input for AI form generation
  

  // Loading state while AI is extracting data
  

  // Loading state while interaction is being saved
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
  if (!extractedInteraction) {
    return;
  }

  console.log(
    "Populating form with extracted interaction:",
    extractedInteraction
  );

  setFormData({
    hcp_name: extractedInteraction.hcp_name || "",
    interaction_type: extractedInteraction.interaction_type || "",
    interaction_date: extractedInteraction.interaction_date || "",
    topics_discussed: extractedInteraction.topics_discussed || "",
    notes: extractedInteraction.notes || "",
    follow_up_required:
      extractedInteraction.follow_up_required || false,
    follow_up_date: extractedInteraction.follow_up_date || "",
  });
}, [extractedInteraction]);

  const handleChange = (event) => {
    const { name, value, type, checked } = event.target;

    setFormData({
      ...formData,
      [name]: type === "checkbox" ? checked : value,
    });
  };


  // Generate form data using AI
  


  // Save interaction
  const handleSubmit = async (event) => {
    event.preventDefault();

    console.log("SAVE BUTTON CLICKED");
    console.log("Form Data:", formData);

    setIsSaving(true);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/interactions",
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json",
          },

          body: JSON.stringify({
            hcp_name: formData.hcp_name,

            interaction_type:
              formData.interaction_type,

            interaction_date:
              formData.interaction_date,

            topics_discussed:
              formData.topics_discussed,

            notes:
              formData.notes,

            follow_up_required:
              formData.follow_up_required,

            follow_up_date:
              formData.follow_up_required
                ? formData.follow_up_date
                : null,
          }),
        }
      );

      console.log(
        "Response status:",
        response.status
      );

      const data = await response.json();

      console.log(
        "Backend response:",
        data
      );

      if (!response.ok) {
        alert(
          "Backend error: " +
          JSON.stringify(data)
        );

        return;
      }

      // Store AI Summary and Recommended Action
      setAiResult({
        ai_summary:
          data.ai_summary,

        recommended_action:
          data.recommended_action,
      });

      console.log(
        "AI RESULT SET:",
        data
      );

      alert(
        "Interaction saved successfully!"
      );


      // Clear structured form
      setFormData({
        hcp_name: "",
        interaction_type: "",
        interaction_date: "",
        topics_discussed: "",
        notes: "",
        follow_up_required: false,
        follow_up_date: "",
      });


      // Clear natural language AI input
      

    } catch (error) {
      console.error(
        "FETCH ERROR:",
        error
      );

      alert(
        "Connection error: " +
        error.message
      );

    } finally {
      setIsSaving(false);
    }
  };


  return (
    <div className="interaction-form">

      <h2>Log Interaction</h2>


      

      


      {/* STRUCTURED FORM */}

      <form onSubmit={handleSubmit} className="structured-form">

        <h2>Interaction Details</h2>

        <div className="form-row">

          <div className="form-group">
            <label>HCP Name</label>

            <input
              type="text"
              name="hcp_name"
              value={formData.hcp_name}
              onChange={handleChange}
              placeholder="Enter HCP Name"
              required
            />
          </div>

          <div className="form-group">
            <label>Interaction Type</label>

            <select
              name="interaction_type"
              value={formData.interaction_type}
              onChange={handleChange}
              required
            >
              <option value="">Select Interaction Type</option>

              <option value="In-Person Meeting">
                In-Person Meeting
              </option>

              <option value="Video Call">
                Video Call
              </option>

              <option value="Phone Call">
                Phone Call
              </option>

            </select>

          </div>

        </div>


        <div className="form-row">

          <div className="form-group">

            <label>Interaction Date</label>

            <input
              type="date"
              name="interaction_date"
              value={formData.interaction_date}
              onChange={handleChange}
              required
            />

          </div>


          <div className="form-group">

            <label>Follow-up Date</label>

            <input
              type="date"
              name="follow_up_date"
              value={formData.follow_up_date}
              onChange={handleChange}
              disabled={!formData.follow_up_required}
            />

          </div>

        </div>


        <div className="form-group full-width">

          <label>Topics Discussed</label>

          <textarea
            name="topics_discussed"
            value={formData.topics_discussed}
            onChange={handleChange}
            placeholder="Describe the discussion..."
            required
          />

        </div>


        <div className="form-group full-width">

          <label>Notes / Outcomes</label>

          <textarea
            name="notes"
            value={formData.notes}
            onChange={handleChange}
            placeholder="Enter meeting notes..."
          />

        </div>


        <div className="follow-up-section">

          <label className="checkbox-label">

            <input
              type="checkbox"
              name="follow_up_required"
              checked={formData.follow_up_required}
              onChange={handleChange}
            />

            Follow-up Required

          </label>

        </div>


        <button
          type="submit"
          disabled={isSaving}
          className="save-btn"
        >

          {isSaving ? "Saving..." : "Save Interaction"}

        </button>

      </form>


      {/* AI RESULT SECTION */}

      {aiResult && (

        <div className="ai-result">

          <hr />

          <h2>
            AI Interaction Analysis
          </h2>


          <div className="ai-summary">

            <h3>AI Summary</h3>

            <p>
              {aiResult.ai_summary}
            </p>

          </div>


          <div className="recommended-action">

            <h3>
              Recommended Action
            </h3>

            <p>
              {
                aiResult.recommended_action
              }
            </p>

          </div>

        </div>

      )}

    </div>
  );
}


export default InteractionForm;