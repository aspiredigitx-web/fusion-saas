"""
Orchestrator Request Schema
"""

from pydantic import BaseModel, Field
from typing import Dict, Any, Optional


class OrchestratorRequest(BaseModel):
    """Request schema for agent orchestration"""

    event_type: str = Field(
        ..., description="Type of event (e.g., 'missed_call', 'inactivity', 'retention')"
    )
    client_id: str = Field(..., description="Client ID for the event")
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Additional metadata for the event"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "event_type": "missed_call",
                "client_id": "client-123",
                "metadata": {"phone": "+1234567890", "timestamp": "2024-01-01T00:00:00Z"},
            }
        }
