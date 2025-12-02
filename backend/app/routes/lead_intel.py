"""
Lead Intelligence Routes - Scoring and Classification
"""

from fastapi import APIRouter, HTTPException, status, Depends
from typing import Dict, Any
import uuid
from datetime import datetime
from app.schemas.lead_intel import (
    LeadScoreRequest,
    LeadScoreResponse,
    LeadClassifyRequest,
    LeadClassifyResponse,
)
from app.services.orchestrator_service import orchestrator_service
from app.core.database import db_service
from app.core.middleware import get_current_user_id
from app.core.event_logger import event_logger
from app.utils.logger import logger

router = APIRouter(prefix="/lead", tags=["lead-intelligence"])


@router.post("/score", response_model=LeadScoreResponse)
async def score_lead(request: LeadScoreRequest, user_id: str = Depends(get_current_user_id)):
    """
    Score a lead based on their message

    Args:
        request: Lead score request with message and client_id
        user_id: Authenticated user ID (from Bearer token)

    Returns:
        LeadScoreResponse with score, category, and reason
    """
    try:
        logger.info(f"Lead scoring request for client: {request.client_id}")

        # Call orchestrator with lead_scoring event type
        orchestrator_result = await orchestrator_service.orchestrate(
            event_type="lead_scoring",
            client_id=request.client_id,
            metadata={
                "message": request.message,
                "query": request.message,
                "intent": "lead_scoring",
            },
        )

        if not orchestrator_result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Orchestration failed: {orchestrator_result.get('error')}",
            )

        # Extract score data from orchestrator output
        output = orchestrator_result.get("output", {})

        # Parse agent output - expect structure like:
        # {"score": 85, "category": "HOT", "reason": "...", "metadata": {...}}
        score = output.get("score", 50)  # Default to 50 if not provided
        category = output.get("category", "WARM")  # Default to WARM
        reason = output.get("reason", "Default scoring")
        metadata = output.get("metadata", {})

        # Ensure category is valid
        if category not in ["HOT", "WARM", "COLD"]:
            category = "WARM"

        # Ensure score is in valid range
        score = max(0, min(100, int(score)))

        # Save to Supabase lead_scores table
        score_data = {
            "id": str(uuid.uuid4()),
            "lead_id": request.client_id,
            "score": score,
            "category": category,
            "reason": reason,
            "metadata": metadata,
            "created_at": datetime.utcnow().isoformat(),
        }

        try:
            result = db_service.get_table("lead_scores").insert(score_data).execute()
            if not result.data:
                logger.warning("Failed to insert lead score into Supabase")
        except Exception as e:
            logger.error(f"Error saving lead score to Supabase: {str(e)}")
            # Continue even if save fails

        # Log event
        await event_logger.log_event(
            user_id=user_id,
            action="lead_score",
            resource_type="lead",
            resource_id=request.client_id,
            details={
                "score": score,
                "category": category,
                "reason": reason,
                "message": request.message,
            },
            status="success",
        )

        return LeadScoreResponse(
            success=True,
            lead_id=request.client_id,
            score=score,
            category=category,
            reason=reason,
            metadata=metadata,
            created_at=score_data["created_at"],
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in lead scoring: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lead scoring failed: {str(e)}",
        )


@router.post("/classify", response_model=LeadClassifyResponse)
async def classify_lead(request: LeadClassifyRequest, user_id: str = Depends(get_current_user_id)):
    """
    Classify a lead based on their message

    Args:
        request: Lead classification request with message
        user_id: Authenticated user ID (from Bearer token)

    Returns:
        LeadClassifyResponse with lead_type, confidence, and metadata
    """
    try:
        # Generate lead_id if not provided
        lead_id = request.client_id or f"lead_{uuid.uuid4().hex[:8]}"

        logger.info(f"Lead classification request for lead: {lead_id}")

        # Call orchestrator with lead_classification event type
        orchestrator_result = await orchestrator_service.orchestrate(
            event_type="lead_classification",
            client_id=lead_id,
            metadata={
                "message": request.message,
                "query": request.message,
                "intent": "lead_classification",
            },
        )

        if not orchestrator_result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Orchestration failed: {orchestrator_result.get('error')}",
            )

        # Extract classification data from orchestrator output
        output = orchestrator_result.get("output", {})

        # Parse agent output - expect structure like:
        # {"lead_type": "new_client", "confidence": 0.85, "metadata": {...}}
        lead_type = output.get("lead_type", "casual")  # Default to casual
        confidence = output.get("confidence", 0.5)  # Default to 0.5
        metadata = output.get("metadata", {})

        # Ensure lead_type is valid
        valid_types = [
            "new_client",
            "existing_client",
            "spam",
            "price_shopper",
            "high_value",
            "casual",
        ]
        if lead_type not in valid_types:
            lead_type = "casual"

        # Ensure confidence is in valid range
        confidence = max(0.0, min(1.0, float(confidence)))

        # Save to Supabase lead_intel table
        intel_data = {
            "id": str(uuid.uuid4()),
            "lead_id": lead_id,
            "lead_type": lead_type,
            "confidence": confidence,
            "metadata": metadata,
            "created_at": datetime.utcnow().isoformat(),
        }

        try:
            result = db_service.get_table("lead_intel").insert(intel_data).execute()
            if not result.data:
                logger.warning("Failed to insert lead intel into Supabase")
        except Exception as e:
            logger.error(f"Error saving lead intel to Supabase: {str(e)}")
            # Continue even if save fails

        # Log event
        await event_logger.log_event(
            user_id=user_id,
            action="lead_classify",
            resource_type="lead",
            resource_id=lead_id,
            details={
                "lead_type": lead_type,
                "confidence": confidence,
                "message": request.message,
            },
            status="success",
        )

        return LeadClassifyResponse(
            success=True,
            lead_id=lead_id,
            lead_type=lead_type,
            confidence=confidence,
            metadata=metadata,
            created_at=intel_data["created_at"],
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in lead classification: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lead classification failed: {str(e)}",
        )
