import json
from datetime import date

from langchain_groq import ChatGroq


llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)


def extract_interaction_data(user_input: str):

    # Get current date so AI can understand
    # words such as "today" and relative follow-up dates
    current_date = date.today()

    prompt = f"""
You are an AI assistant for a life-sciences CRM.

Extract structured HCP interaction information from the user's text without losing any important details. Preserve all clinical recommendations, tests, medicines, reports, instructions, and follow-up requirements.

CURRENT DATE:
{current_date}

User Input:
{user_input}

Return ONLY one valid JSON object.

Use exactly this structure:

{{
    "hcp_name": "",
    "interaction_type": "",
    "interaction_date": "",
    "topics_discussed": "",
    "notes": "",
    "follow_up_required": false,
    "follow_up_date": null
}}

Rules:

1. interaction_date and follow_up_date must use YYYY-MM-DD format.

2. Use the CURRENT DATE to understand relative date expressions.

3. If the user says "today", use the CURRENT DATE.

4. If the user mentions a relative follow-up date such as:
   - tomorrow
   - after 7 days
   - next week
   - on the 8th day

   calculate the follow-up date using the CURRENT DATE or interaction date.

5. interaction_type should preferably be one of:
   - In-Person Meeting
   - Video Call
   - Phone Call

6. If follow-up is required:
   follow_up_required must be true.

7. If follow-up is not required:
   follow_up_required must be false
   and follow_up_date must be null.

8. If information is missing, use an empty string or null.

9. Do not explain your answer.

10. Do not use Markdown.

11. Do not use ```json code blocks.

12. Do not write any text before or after the JSON object.

13. Return exactly ONE JSON object.

14. Preserve all important medical, clinical, recommendation, and follow-up details from the user input.

15. The notes field must include all recommendations, medicines, tests, reports, instructions, and follow-up requirements mentioned by the user.

16. Do not omit follow-up instructions from the notes field even when follow_up_required and follow_up_date are separately extracted.

17. Do not excessively summarize the user's information. Preserve important details while making the text professionally written.
"""

    response = llm.invoke(prompt).content

    print("RAW AI EXTRACTION RESPONSE:")
    print(response)

    # Clean possible Markdown formatting
    cleaned_response = (
        response
        .replace("```json", "")
        .replace("```", "")
        .strip()
    )

    # Find the first JSON object
    start_index = cleaned_response.find("{")

    if start_index == -1:
        raise ValueError(
            "No JSON object found in AI response"
        )

    # Use JSONDecoder to extract only the FIRST
    # valid JSON object and ignore extra LLM text/data
    decoder = json.JSONDecoder()

    extracted_data, _ = decoder.raw_decode(
        cleaned_response[start_index:]
    )

    return extracted_data