from typing import List

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware

from app import db_models, models
from app.database import Base, engine, get_db
from app.agent.interaction_extractor import extract_interaction_data
from app.agent.tools import (
    get_interactions as agent_get_interactions,
    log_interaction,
    edit_interaction,
    search_hcp_interactions,
    get_follow_ups,
)

from app.agent.graph import crm_agent

# Reusable AI analysis function
from app.agent.interaction_ai import generate_interaction_analysis


app = FastAPI(
    title="AI-First CRM API",
    description="Backend API for managing HCP interactions",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {
        "message": "AI-First CRM Backend is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# CREATE INTERACTION
# --------------------------------------------------

@app.post(
    "/interactions",
    response_model=models.InteractionResponse
)
def create_interaction(
    interaction: models.InteractionCreate,
    db: Session = Depends(get_db)
):

    # Convert Pydantic model into dictionary
    interaction_data = interaction.model_dump()

    # Generate AI Summary and Recommended Action
    ai_summary, recommended_action = (
        generate_interaction_analysis(
            interaction_data
        )
    )

    # Create database interaction
    new_interaction = db_models.Interaction(
        **interaction_data,
        ai_summary=ai_summary,
        recommended_action=recommended_action
    )

    # Save interaction
    db.add(new_interaction)

    db.commit()

    db.refresh(new_interaction)

    return new_interaction


# --------------------------------------------------
# GET ALL INTERACTIONS
# --------------------------------------------------

@app.get(
    "/interactions",
    response_model=List[models.InteractionResponse]
)
def get_interactions(
    db: Session = Depends(get_db)
):

    interactions = db.query(
        db_models.Interaction
    ).all()

    return interactions


# --------------------------------------------------
# UPDATE INTERACTION
# --------------------------------------------------

@app.put(
    "/interactions/{interaction_id}",
    response_model=models.InteractionResponse
)
def update_interaction(
    interaction_id: int,
    updated_interaction: models.InteractionCreate,
    db: Session = Depends(get_db)
):

    interaction = db.query(
        db_models.Interaction
    ).filter(
        db_models.Interaction.id == interaction_id
    ).first()

    if interaction is None:
        raise HTTPException(
            status_code=404,
            detail="Interaction not found"
        )

    # Update interaction fields
    for key, value in updated_interaction.model_dump().items():
        setattr(interaction, key, value)

    # Prepare UPDATED data for AI analysis
    interaction_data = {
        "hcp_name": interaction.hcp_name,
        "interaction_type": interaction.interaction_type,
        "interaction_date": str(interaction.interaction_date),
        "topics_discussed": interaction.topics_discussed,
        "notes": interaction.notes,
        "follow_up_required": interaction.follow_up_required,
        "follow_up_date": (
            str(interaction.follow_up_date)
            if interaction.follow_up_date
            else None
        ),
    }

    # Regenerate AI Summary and Recommended Action
    ai_summary, recommended_action = (
        generate_interaction_analysis(
            interaction_data
        )
    )

    # Update AI fields
    interaction.ai_summary = ai_summary
    interaction.recommended_action = recommended_action

    # Save all changes
    db.commit()

    db.refresh(interaction)

    return interaction

# --------------------------------------------------
# TEST TOOL - GET INTERACTIONS
# --------------------------------------------------

@app.get("/test-tools/get-interactions")
def test_get_interactions():

    result = agent_get_interactions.invoke({})

    return {
        "result": result
    }


# --------------------------------------------------
# TEST TOOL - LOG INTERACTION
# --------------------------------------------------

@app.post("/test-tools/log-interaction")
def test_log_interaction():

    result = log_interaction.invoke({

        "hcp_name": "Dr. Ananya Sharma",

        "interaction_type":
            "In-Person Meeting",

        "interaction_date":
            "2026-07-09",

        "topics_discussed":
            "Discussed Product X efficacy and clinical study results",

        "notes":
            "Doctor requested product brochures",

        "follow_up_required": True,

        "follow_up_date":
            "2026-07-16"
    })

    return {
        "result": result
    }


# --------------------------------------------------
# TEST TOOL - EDIT INTERACTION
# --------------------------------------------------

@app.put(
    "/test-tools/edit-interaction/{interaction_id}"
)
def test_edit_interaction(
    interaction_id: int
):

    result = edit_interaction.invoke({

        "interaction_id":
            interaction_id,

        "notes":
            "Doctor requested brochures and additional clinical trial information",

        "follow_up_date":
            "2026-07-20"
    })

    return {
        "result": result
    }


# --------------------------------------------------
# TEST TOOL - SEARCH HCP
# --------------------------------------------------

@app.get(
    "/test-tools/search/{hcp_name}"
)
def test_search_hcp(
    hcp_name: str
):

    result = search_hcp_interactions.invoke({

        "hcp_name":
            hcp_name
    })

    return {
        "result": result
    }


# --------------------------------------------------
# TEST TOOL - FOLLOW UPS
# --------------------------------------------------

@app.get(
    "/test-tools/follow-ups"
)
def test_follow_ups():

    result = get_follow_ups.invoke({})

    return {
        "result": result
    }


# --------------------------------------------------
# TEST LANGGRAPH AGENT
# --------------------------------------------------

@app.get("/test-agent")
def test_agent():

    result = crm_agent.invoke(
        {
            "messages": [
                (
                    "user",
                    "Show me all HCP interactions"
                )
            ]
        },
        config={
            "configurable": {
                "thread_id":
                    "test-agent-thread"
            }
        }
    )

    return {
        "response":
            result["messages"][-1].content
    }


# --------------------------------------------------
# LANGGRAPH AI CHAT
# --------------------------------------------------

@app.post("/agent/chat")
def agent_chat(
    request: models.ChatRequest
):

    config = {
        "configurable": {
            "thread_id":
                request.thread_id
        }
    }

    result = crm_agent.invoke(
        {
            "messages": [
                (
                    "user",
                    request.message
                )
            ]
        },
        config=config
    )

    return {
        "response":
            result["messages"][-1].content,

        "thread_id":
            request.thread_id
    }
@app.post("/interactions/extract")
def extract_interaction(request: models.ExtractionRequest):

    try:

        extracted_data = extract_interaction_data(
            request.text
        )

        return extracted_data

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"AI extraction failed: {str(error)}"
        )    