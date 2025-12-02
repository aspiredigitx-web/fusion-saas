"""
Lead Intelligence Schemas
"""

from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
from datetime import datetime


class LeadScoreRequest(BaseModel):
    """Request schema for lead scoring"""

    message: str = Field(..., description="Message from the lead")
    client_id: str = Field(..., description="Client/Lead ID")


class LeadScoreResponse(BaseModel):
    """Response schema for lead scoring"""

    success: bool
    lead_id: str
    score: int = Field(..., ge=0, le=100, description="Score from 0-100")
    category: str = Field(..., description="HOT, WARM, or COLD")
    reason: str = Field(..., description="Reason for the score")
    metadata: Optional[Dict[str, Any]] = None
    created_at: str


class LeadClassifyRequest(BaseModel):
    """Request schema for lead classification"""

    message: str = Field(..., description="Message from the lead")
    client_id: Optional[str] = Field(None, description="Optional client/lead ID")


class LeadClassifyResponse(BaseModel):
    """Response schema for lead classification"""

    success: bool
    lead_id: Optional[str] = None
    lead_type: str = Field(
        ...,
        description="new_client, existing_client, spam, price_shopper, high_value, casual",
    )
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score 0-1")
    metadata: Optional[Dict[str, Any]] = None
    created_at: str
