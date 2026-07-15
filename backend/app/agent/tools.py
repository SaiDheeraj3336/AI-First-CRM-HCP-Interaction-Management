from datetime import date
from typing import Optional

from langchain_core.tools import tool

from app.database import SessionLocal
from app import db_models
from app.db_models import Interaction
from app.agent.interaction_ai import generate_interaction_analysis


# --------------------------------------------------
# GET ALL INTERACTIONS
# --------------------------------------------------

@tool
def get_interactions() -> str:
    """Retrieve all HCP interactions stored in the CRM database."""

    db = SessionLocal()

    try:
        interactions = db.query(
            db_models.Interaction
        ).all()

        if not interactions:
            return "No interactions found."

        results = []

        for interaction in interactions:
            results.append({
                "id": interaction.id,
                "hcp_name": interaction.hcp_name,
                "interaction_type": interaction.interaction_type,
                "interaction_date": str(
                    interaction.interaction_date
                ),
                "topics_discussed":
                    interaction.topics_discussed,
                "notes":
                    interaction.notes,
                "follow_up_required":
                    interaction.follow_up_required,
                "follow_up_date": (
                    str(interaction.follow_up_date)
                    if interaction.follow_up_date
                    else None
                ),
                "ai_summary":
                    interaction.ai_summary,
                "recommended_action":
                    interaction.recommended_action,
            })

        return str(results)

    except Exception as error:
        return (
            f"Error retrieving interactions: "
            f"{str(error)}"
        )

    finally:
        db.close()


# --------------------------------------------------
# LOG NEW INTERACTION
# --------------------------------------------------

@tool
def log_interaction(
    hcp_name: str,
    interaction_type: str,
    interaction_date: str,
    topics_discussed: str,
    notes: Optional[str] = None,
    follow_up_required: bool = False,
    follow_up_date: Optional[str] = None
) -> str:
    """
    Log a new HCP interaction in the CRM database.

    Automatically generates an AI summary and recommended
    next action before saving the interaction.
    """

    db = SessionLocal()

    try:

        # ------------------------------------------
        # Prepare interaction data for AI analysis
        # ------------------------------------------

        interaction_data = {
            "hcp_name": hcp_name,
            "interaction_type": interaction_type,
            "interaction_date": interaction_date,
            "topics_discussed": topics_discussed,
            "notes": notes,
            "follow_up_required": follow_up_required,
            "follow_up_date": follow_up_date,
        }

        # ------------------------------------------
        # Generate AI Summary + Recommendation
        # ------------------------------------------

        ai_summary, recommended_action = (
            generate_interaction_analysis(
                interaction_data
            )
        )

        # ------------------------------------------
        # Create database record
        # ------------------------------------------

        new_interaction = db_models.Interaction(
            hcp_name=hcp_name,

            interaction_type=interaction_type,

            interaction_date=date.fromisoformat(
                interaction_date
            ),

            topics_discussed=topics_discussed,

            notes=notes,

            follow_up_required=follow_up_required,

            follow_up_date=(
                date.fromisoformat(follow_up_date)
                if follow_up_date
                else None
            ),

            ai_summary=ai_summary,

            recommended_action=recommended_action,
        )

        # ------------------------------------------
        # Save to MySQL
        # ------------------------------------------

        db.add(new_interaction)

        db.commit()

        db.refresh(new_interaction)

        return (
            f"Interaction logged successfully. "
            f"Interaction ID: {new_interaction.id}. "
            f"AI Summary: {new_interaction.ai_summary} "
            f"Recommended Action: "
            f"{new_interaction.recommended_action}"
        )

    except Exception as error:

        db.rollback()

        return (
            f"Error logging interaction: "
            f"{str(error)}"
        )

    finally:
        db.close()


# --------------------------------------------------
# EDIT INTERACTION
# --------------------------------------------------

@tool
def edit_interaction(
    interaction_id: int,
    hcp_name: Optional[str] = None,
    interaction_type: Optional[str] = None,
    interaction_date: Optional[str] = None,
    topics_discussed: Optional[str] = None,
    notes: Optional[str] = None,
    follow_up_required: Optional[bool] = None,
    follow_up_date: Optional[str] = None
) -> str:
    """
    Edit an existing HCP interaction.

    After updating the interaction, automatically regenerate
    the AI summary and recommended action.
    """

    db = SessionLocal()

    try:
        interaction = db.query(
            db_models.Interaction
        ).filter(
            db_models.Interaction.id == interaction_id
        ).first()

        if interaction is None:
            return (
                f"Interaction ID {interaction_id} "
                f"was not found."
            )

        # Update only the fields provided by the user

        if hcp_name is not None:
            interaction.hcp_name = hcp_name

        if interaction_type is not None:
            interaction.interaction_type = interaction_type

        if interaction_date is not None:
            interaction.interaction_date = (
                date.fromisoformat(interaction_date)
            )

        if topics_discussed is not None:
            interaction.topics_discussed = topics_discussed

        if notes is not None:
            interaction.notes = notes

        if follow_up_required is not None:
            interaction.follow_up_required = follow_up_required

        if follow_up_date is not None:
            interaction.follow_up_date = (
                date.fromisoformat(follow_up_date)
            )

        # Prepare the UPDATED interaction data for AI analysis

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

        # Generate NEW AI Summary + Recommended Action

        ai_summary, recommended_action = (
            generate_interaction_analysis(
                interaction_data
            )
        )

        # Update AI-generated fields

        interaction.ai_summary = ai_summary
        interaction.recommended_action = recommended_action

        # Save everything to MySQL

        db.commit()

        db.refresh(interaction)

        return (
            f"Interaction ID {interaction_id} "
            f"updated successfully. "
            f"AI Summary and Recommended Action "
            f"were regenerated."
        )

    except Exception as error:

        db.rollback()

        return (
            f"Error editing interaction: "
            f"{str(error)}"
        )

    finally:
        db.close()

# --------------------------------------------------
# SEARCH INTERACTIONS BY HCP NAME
# --------------------------------------------------

@tool
def search_hcp_interactions(
    hcp_name: str
) -> str:
    """Search CRM interactions by HCP name."""

    db = SessionLocal()

    try:
        interactions = db.query(
            db_models.Interaction
        ).filter(
            db_models.Interaction.hcp_name.like(
                f"%{hcp_name}%"
            )
        ).order_by(
            db_models.Interaction.interaction_date.asc()
        ).all()

        if not interactions:
            return (
                f"No interactions found for "
                f"{hcp_name}."
            )

        results = []

        for interaction in interactions:
            results.append({
                "id":
                    interaction.id,

                "hcp_name":
                    interaction.hcp_name,

                "interaction_type":
                    interaction.interaction_type,

                "interaction_date":
                    str(interaction.interaction_date),

                "topics_discussed":
                    interaction.topics_discussed,

                "notes":
                    interaction.notes,

                "follow_up_required":
                    interaction.follow_up_required,

                "follow_up_date": (
                    str(interaction.follow_up_date)
                    if interaction.follow_up_date
                    else None
                ),

                "ai_summary":
                    interaction.ai_summary,

                "recommended_action":
                    interaction.recommended_action,
            })

        return str(results)

    except Exception as error:

        return (
            f"Error searching interactions: "
            f"{str(error)}"
        )

    finally:
        db.close()


# --------------------------------------------------
# GET FOLLOW UPS
# --------------------------------------------------

@tool
def get_follow_ups(
    after_date: Optional[str] = None
):
    """
    Retrieve interactions requiring follow-up.

    Args:
        after_date:
        Optional date in YYYY-MM-DD format.

        If provided, only return follow-ups
        scheduled after this date.
    """

    db = SessionLocal()

    try:
        query = db.query(
            Interaction
        ).filter(
            Interaction.follow_up_required == True
        )

        if after_date:

            filter_date = date.fromisoformat(
                after_date
            )

            query = query.filter(
                Interaction.follow_up_date
                > filter_date
            )

        interactions = query.order_by(
            Interaction.follow_up_date.asc()
        ).all()

        if not interactions:
            return "No pending follow-ups found."

        results = []

        for interaction in interactions:
            results.append({
                "id":
                    interaction.id,

                "hcp_name":
                    interaction.hcp_name,

                "interaction_type":
                    interaction.interaction_type,

                "interaction_date":
                    str(interaction.interaction_date),

                "follow_up_date": (
                    str(interaction.follow_up_date)
                    if interaction.follow_up_date
                    else None
                ),

                "notes":
                    interaction.notes,

                "ai_summary":
                    interaction.ai_summary,

                "recommended_action":
                    interaction.recommended_action,
            })

        return results

    except Exception as error:

        return (
            f"Error retrieving follow-ups: "
            f"{str(error)}"
        )

    finally:
        db.close()