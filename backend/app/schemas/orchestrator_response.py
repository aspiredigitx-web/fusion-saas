"""
Orchestrator Response Schema
"""

from pydantic import BaseModel, Field
from typing import Dict, Any, Optional


class OrchestratorResponse(BaseModel):
    """Response schema for agent orchestration"""

    success: bool = Field(..., description="Whether the orchestration was successful")
    event_type: str = Field(..., description="Type of event that was processed")
    client_id: str = Field(..., description="Client ID that was processed")
    agent: str = Field(..., description="Agent that handled the event")
    output: Dict[str, Any] = Field(default_factory=dict, description="Agent output/response")
    error: Optional[str] = Field(None, description="Error message if any")
    timestamp: str = Field(..., description="Timestamp of the response")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "event_type": "missed_call",
                "client_id": "client-123",
                "agent": "meta_agent",
                "output": {"action": "send_followup", "message": "Follow up sent"},
                "error": None,
                "timestamp": "2024-01-01T00:00:00Z",
            }
        }
