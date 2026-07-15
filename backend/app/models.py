from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class InteractionCreate(BaseModel):
    hcp_name: str = Field(..., min_length=2)
    interaction_type: str
    interaction_date: date
    topics_discussed: str
    notes: Optional[str] = None
    follow_up_required: bool = False
    follow_up_date: Optional[date] = None


class InteractionResponse(InteractionCreate):
    id: int

    ai_summary: Optional[str] = None
    recommended_action: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ChatRequest(BaseModel):
    message: str
    thread_id: str = "default-user"

class ExtractionRequest(BaseModel):
    text: str = Field(..., min_length=5)