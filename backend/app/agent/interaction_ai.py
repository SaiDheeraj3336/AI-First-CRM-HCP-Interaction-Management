from langchain_groq import ChatGroq


llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)


def generate_interaction_analysis(interaction):

    prompt = f"""
Analyze the following Healthcare Professional (HCP) interaction.

HCP Name: {interaction['hcp_name']}
Interaction Type: {interaction['interaction_type']}
Interaction Date: {interaction['interaction_date']}
Topics Discussed: {interaction['topics_discussed']}
Notes: {interaction['notes']}
Follow-up Required: {interaction['follow_up_required']}
Follow-up Date: {interaction['follow_up_date']}

Generate EXACTLY these two sections.

AI SUMMARY:
Write a concise professional summary.

RECOMMENDED ACTION:
Write a concise professional recommendation.

Do not call any tools.
Only analyze the information.
"""

    response = llm.invoke(prompt).content

    ai_summary = response
    recommended_action = ""

    if "RECOMMENDED ACTION:" in response:

        parts = response.split(
            "RECOMMENDED ACTION:",
            1
        )

        ai_summary = parts[0].replace(
            "AI SUMMARY:",
            ""
        ).strip()

        recommended_action = parts[1].strip()

    return ai_summary, recommended_action