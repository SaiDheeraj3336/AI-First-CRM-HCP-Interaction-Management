import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import MessagesState, StateGraph, START
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent.tools import (
    get_interactions,
    log_interaction,
    edit_interaction,
    search_hcp_interactions,
    get_follow_ups,
)
from langgraph.checkpoint.memory import MemorySaver

load_dotenv()


tools = [
    get_interactions,
    log_interaction,
    edit_interaction,
    search_hcp_interactions,
    get_follow_ups,
]


llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)


llm_with_tools = llm.bind_tools(tools)


SYSTEM_PROMPT = """
You are an AI assistant for a life-sciences CRM used by field representatives.

Your responsibility is to help users manage interactions with Healthcare
Professionals (HCPs).

You have access to five CRM tools:

1. get_interactions
   Retrieve all logged HCP interactions.

2. log_interaction
   Create a new HCP interaction.

3. edit_interaction
   Modify an existing interaction.

4. search_hcp_interactions
   Search interaction history using an HCP name.

5. get_follow_ups
   Retrieve interactions requiring follow-up.

Use the appropriate tool whenever the user's request requires CRM data
or a CRM operation.

Do not claim that an interaction was created or modified unless the
corresponding tool successfully executed.

Dates supplied to tools must use YYYY-MM-DD format.

If information required to perform an operation is missing, ask the user
for the missing information instead of inventing it.

Keep responses concise and professional.
"""


def assistant_node(state: MessagesState):

    messages = [
        ("system", SYSTEM_PROMPT),
        *state["messages"]
    ]

    response = llm_with_tools.invoke(messages)

    return {
        "messages": [response]
    }


graph_builder = StateGraph(MessagesState)


graph_builder.add_node(
    "assistant",
    assistant_node
)


graph_builder.add_node(
    "tools",
    ToolNode(tools)
)


graph_builder.add_edge(
    START,
    "assistant"
)


graph_builder.add_conditional_edges(
    "assistant",
    tools_condition
)


graph_builder.add_edge(
    "tools",
    "assistant"
)


memory = MemorySaver()

crm_agent = graph_builder.compile(
    checkpointer=memory
)