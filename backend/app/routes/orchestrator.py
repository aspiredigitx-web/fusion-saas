"""
Orchestrator Routes - Agent orchestration endpoint
"""

from fastapi import APIRouter, HTTPException, status, Depends
from app.schemas.orchestrator_request import OrchestratorRequest
from app.schemas.orchestrator_response import OrchestratorResponse
from app.services.orchestrator_service import orchestrator_service
from app.core.middleware import get_current_user_id
from app.core.event_logger import event_logger
from app.utils.logger import logger

router = APIRouter(prefix="/agents", tags=["orchestrator"])


@router.post("/orchestrate", response_model=OrchestratorResponse)
async def orchestrate_agent(
    request: OrchestratorRequest, user_id: str = Depends(get_current_user_id)
):
    """
    Orchestrate agent execution for an event

    Args:
        request: Orchestrator request with event_type, client_id, and metadata
        user_id: Authenticated user ID (from Bearer token)

    Returns:
        OrchestratorResponse with agent output
    """
    try:
        # Validate request
        if not request.event_type:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="event_type is required"
            )

        if not request.client_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="client_id is required"
            )

        # Log incoming request
        logger.info(
            f"Orchestration request: event_type={request.event_type}, client_id={request.client_id}, user_id={user_id}"
        )

        # Call orchestrator service
        result = await orchestrator_service.orchestrate(
            event_type=request.event_type,
            client_id=request.client_id,
            metadata=request.metadata,
        )

        # Log event to Supabase events table
        try:
            await event_logger.log_event(
                user_id=user_id,
                action="orchestrate_request",
                resource_type="agent",
                resource_id=request.client_id,
                details={
                    "event_type": request.event_type,
                    "client_id": request.client_id,
                    "metadata": request.metadata,
                    "agent": result.get("agent"),
                    "success": result.get("success"),
                },
                status="success" if result.get("success") else "error",
                error_message=result.get("error"),
            )
        except Exception as log_error:
            logger.warning(f"Failed to log orchestration event: {str(log_error)}")

        # Return response
        return OrchestratorResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in orchestration endpoint: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Orchestration failed: {str(e)}",
        )
