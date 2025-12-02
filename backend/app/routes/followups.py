"""
Follow-up Engine Routes
"""

from fastapi import APIRouter, HTTPException, status, Depends
from typing import Dict, Any
import uuid
from app.schemas.followups import (
    FollowupSuggestRequest,
    FollowupSuggestResponse,
    FollowupAutoRequest,
    FollowupAutoResponse,
    FollowupSequenceStep,
)
from app.services.orchestrator_service import orchestrator_service
from app.core.middleware import get_current_user_id
from app.core.event_logger import event_logger
from app.utils.logger import logger

router = APIRouter(prefix="/followups", tags=["followups"])


@router.post("/suggest", response_model=FollowupSuggestResponse)
async def suggest_followup(
    request: FollowupSuggestRequest, user_id: str = Depends(get_current_user_id)
):
    """
    Suggest next follow-up message for a lead

    Args:
        request: Follow-up suggestion request
        user_id: Authenticated user ID (from Bearer token)

    Returns:
        FollowupSuggestResponse with suggested message and metadata
    """
    try:
        logger.info(
            f"Follow-up suggest request for lead: {request.lead_id}, client: {request.client_id}"
        )

        # Prepare metadata for orchestrator
        metadata = {
            "message": request.message,
            "query": request.message,
            "intent": "followup_suggest",
            "channel": request.channel,
            "tone": request.tone,
        }

        # Add context if provided
        if request.context:
            metadata.update(request.context)

        # Use lead_id or client_id as identifier
        identifier = request.lead_id or request.client_id or "unknown"

        # Call orchestrator with followup_suggest event type
        orchestrator_result = await orchestrator_service.orchestrate(
            event_type="followup_suggest",
            client_id=identifier,
            metadata=metadata,
        )

        if not orchestrator_result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Orchestration failed: {orchestrator_result.get('error')}",
            )

        # Extract AI output
        ai_output = orchestrator_result.get("output", {})

        # Parse expected structure:
        # { "message": "...", "explanation": "...", "recommended_delay_hours": 24, "metadata": {...} }
        suggested_message = ai_output.get("message", "Thank you for your interest.")
        explanation = ai_output.get("explanation")
        recommended_delay_hours = ai_output.get("recommended_delay_hours", 24)
        response_metadata = ai_output.get("metadata", {})

        # Validate recommended_delay_hours is in valid range
        if recommended_delay_hours is not None:
            recommended_delay_hours = max(0, min(168, int(recommended_delay_hours)))

        # Log follow-up event
        await event_logger.log_followup_event(
            event_type="followup_suggest",
            lead_id=request.lead_id,
            client_id=request.client_id,
            channel=request.channel,
            payload={
                "message": request.message,
                "tone": request.tone,
                "context": request.context,
            },
            ai_output=ai_output,
        )

        return FollowupSuggestResponse(
            success=True,
            suggested_message=suggested_message,
            explanation=explanation,
            recommended_delay_hours=recommended_delay_hours,
            metadata=response_metadata,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in follow-up suggest: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Follow-up suggestion failed: {str(e)}",
        )


@router.post("/auto", response_model=FollowupAutoResponse)
async def create_auto_followup(
    request: FollowupAutoRequest, user_id: str = Depends(get_current_user_id)
):
    """
    Create auto follow-up sequence for a lead

    Args:
        request: Auto follow-up request
        user_id: Authenticated user ID (from Bearer token)

    Returns:
        FollowupAutoResponse with sequence steps
    """
    try:
        logger.info(f"Auto follow-up request for lead: {request.lead_id}")

        # Prepare metadata for orchestrator
        metadata = {
            "entry_message": request.entry_message,
            "query": request.entry_message,
            "intent": "followup_auto",
            "channel": request.channel,
            "tone": request.tone,
        }

        # Add context if provided
        if request.context:
            metadata.update(request.context)

        # Use lead_id or client_id as identifier
        identifier = request.lead_id or request.client_id or "unknown"

        # Call orchestrator with followup_auto event type
        orchestrator_result = await orchestrator_service.orchestrate(
            event_type="followup_auto",
            client_id=identifier,
            metadata=metadata,
        )

        if not orchestrator_result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Orchestration failed: {orchestrator_result.get('error')}",
            )

        # Extract AI output
        ai_output = orchestrator_result.get("output", {})

        # Parse expected structure:
        # { "sequence_id": "...", "steps": [ { "step_number":1,"delay_hours":0,"message":"..."}, ... ], "metadata": {...} }
        sequence_id = ai_output.get("sequence_id", str(uuid.uuid4()))
        steps_data = ai_output.get("steps", [])
        response_metadata = ai_output.get("metadata", {})

        # Validate and convert steps
        steps = []
        for step_data in steps_data:
            if isinstance(step_data, dict):
                step = FollowupSequenceStep(
                    step_number=step_data.get("step_number", len(steps) + 1),
                    delay_hours=max(0, step_data.get("delay_hours", 0)),
                    message=step_data.get("message", ""),
                )
                steps.append(step)

        # If no steps provided, create a default single step
        if not steps:
            steps = [
                FollowupSequenceStep(
                    step_number=1, delay_hours=0, message="Thank you for your interest."
                )
            ]

        # Log follow-up event
        await event_logger.log_followup_event(
            event_type="followup_auto",
            lead_id=request.lead_id,
            client_id=request.client_id,
            channel=request.channel,
            payload={
                "entry_message": request.entry_message,
                "tone": request.tone,
                "context": request.context,
            },
            ai_output=ai_output,
        )

        return FollowupAutoResponse(
            success=True,
            sequence_id=sequence_id,
            steps=steps,
            metadata=response_metadata,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in auto follow-up: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Auto follow-up creation failed: {str(e)}",
        )
