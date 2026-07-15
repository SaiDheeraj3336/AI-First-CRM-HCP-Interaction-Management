from sqlalchemy import Boolean, Column, Date, Integer, String, Text

from app.database import Base


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)

    hcp_name = Column(
        String(100),
        nullable=False
    )

    interaction_type = Column(
        String(50),
        nullable=False
    )

    interaction_date = Column(
        Date,
        nullable=False
    )

    topics_discussed = Column(
        Text,
        nullable=False
    )

    notes = Column(
        Text,
        nullable=True
    )

    follow_up_required = Column(
        Boolean,
        default=False
    )

    follow_up_date = Column(
        Date,
        nullable=True
    )

    # AI-generated interaction summary
    ai_summary = Column(
        Text,
        nullable=True
    )

    # AI-generated recommended next action
    recommended_action = Column(
        Text,
        nullable=True
    )