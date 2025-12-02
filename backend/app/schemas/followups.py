"""
Follow-up Engine Schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List, Literal


class FollowupSuggestRequest(BaseModel):
    """Request schema for follow-up suggestion"""

    lead_id: Optional[str] = Field(None, description="Lead ID")
    client_id: Optional[str] = Field(None, description="Client ID")
    channel: Literal["sms"] = Field("sms", description="Communication channel")
    message: str = Field(..., description="Last inbound/outbound message")
    context: Optional[Dict[str, Any]] = Field(
        None, description="Extra info like lead_score, lead_type"
    )
    tone: Optional[Literal["ava", "leo"]] = Field("leo", description="Tone for the message")

    class Config:
        arbitrary_types_allowed = True


class FollowupSuggestResponse(BaseModel):
    """Response schema for follow-up suggestion"""

    success: bool
    suggested_message: str = Field(..., description="AI-generated follow-up message")
    explanation: Optional[str] = Field(None, description="Explanation for the suggestion")
    recommended_delay_hours: Optional[int] = Field(
        None, ge=0, le=168, description="Recommended delay in hours (0-168)"
    )
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

    class Config:
        arbitrary_types_allowed = True


class FollowupAutoRequest(BaseModel):
    """Request schema for auto follow-up sequence"""

    lead_id: str = Field(..., description="Lead ID")
    client_id: Optional[str] = Field(None, description="Client ID")
    channel: Literal["sms"] = Field("sms", description="Communication channel")
    entry_message: str = Field(..., description="Initial missed/first message")
    context: Optional[Dict[str, Any]] = Field(
        None, description="Extra context like lead_score, lead_type"
    )
    tone: Optional[Literal["ava", "leo"]] = Field("leo", description="Tone for the sequence")

    class Config:
        arbitrary_types_allowed = True


class FollowupSequenceStep(BaseModel):
    """Schema for a single step in a follow-up sequence"""

    step_number: int = Field(..., ge=1, description="Step number in sequence")
    delay_hours: int = Field(..., ge=0, description="Delay in hours before this step")
    message: str = Field(..., description="Message content for this step")

    class Config:
        arbitrary_types_allowed = True


class FollowupAutoResponse(BaseModel):
    """Response schema for auto follow-up sequence"""

    success: bool
    sequence_id: str = Field(..., description="Unique sequence identifier")
    steps: List[FollowupSequenceStep] = Field(..., description="List of sequence steps")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

    class Config:
        arbitrary_types_allowed = True
