"""
Orchestrator Service - Maps event types to agents and orchestrates execution
"""

from typing import Dict, Any, Optional
from datetime import datetime
from app.core.event_logger import event_logger
from app.utils.logger import logger

try:
    from agents.meta.meta_agent import MetaAgent

    META_AGENT_AVAILABLE = True
except ImportError as e:
    logger.warning(f"MetaAgent not available: {str(e)}")
    META_AGENT_AVAILABLE = False
    MetaAgent = None


class OrchestratorService:
    """Service for orchestrating agent execution based on event types"""

    def __init__(self):
        self.meta_agent = None
        if META_AGENT_AVAILABLE:
            try:
                self.meta_agent = MetaAgent()
            except Exception as e:
                logger.warning(f"Failed to initialize MetaAgent: {str(e)}")

        # Map event types to agent names
        self.event_type_map = {
            "missed_call": "meta_agent",
            "inactivity": "meta_agent",
            "retention": "meta_agent",
            "lead_recovery": "lead_recovery_agent",
            "lead_scoring": "meta_agent",
            "lead_classification": "meta_agent",
            "appointment_reminder": "meta_agent",
            "follow_up": "meta_agent",
            "followup_suggest": "meta_agent",
            "followup_auto": "meta_agent",
            "automation_trigger": "meta_agent",
            "review_sentiment_analysis": "meta_agent",
            "review_response_generation": "meta_agent",
            "new_review": "meta_agent",
            "default": "meta_agent",
        }

    def _get_agent_for_event(self, event_type: str) -> str:
        """Get the agent name for a given event type"""
        return self.event_type_map.get(event_type, self.event_type_map["default"])

    def _prepare_meta_agent_input(
        self, event_type: str, client_id: str, metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Prepare normalized input for meta agent"""
        # Convert event to normalized input format
        query = metadata.get("query", f"Handle {event_type} event for client {client_id}")
        intent = metadata.get("intent", event_type)

        normalized_input = {
            "query": query,
            "intent": intent,
            "event_type": event_type,
            "client_id": client_id,
            "metadata": metadata,
        }

        # Add channel and tone for followup events
        if event_type in ["followup_suggest", "followup_auto"]:
            normalized_input["channel"] = metadata.get("channel", "sms")
            normalized_input["tone"] = metadata.get("tone", "leo")

        return normalized_input

    async def orchestrate(
        self, event_type: str, client_id: str, metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Orchestrate agent execution for an event

        Args:
            event_type: Type of event (e.g., 'missed_call', 'inactivity')
            client_id: Client ID
            metadata: Additional metadata

        Returns:
            Dict with success, agent, output, and error fields
        """
        agent_name = self._get_agent_for_event(event_type)
        timestamp = datetime.utcnow().isoformat()

        try:
            logger.info(
                f"Orchestrating event: {event_type} for client: {client_id} using {agent_name}"
            )

            # Check if meta agent is available
            if agent_name == "meta_agent" and not self.meta_agent:
                raise Exception("MetaAgent is not available. Check dependencies.")

            # Prepare input for meta agent
            normalized_input = self._prepare_meta_agent_input(event_type, client_id, metadata)

            # Get business context from metadata if available
            business_context = metadata.get("business_context")

            # Get conversation_id from metadata if available
            conversation_id = metadata.get("conversation_id")

            # Call meta agent (synchronous call, but we're in async context)
            # Meta agent's run method is synchronous, so we call it directly
            if self.meta_agent:
                output = self.meta_agent.run(
                    normalized_input=normalized_input,
                    business_context=business_context,
                    conversation_id=conversation_id,
                )
            else:
                # Fallback response if meta agent not available
                output = {
                    "story": {"goal": "Handle event", "tone": "neutral"},
                    "template": {"templates": []},
                    "scene": {"ui_instructions": {}},
                    "metadata": {"event_type": event_type, "client_id": client_id},
                }

            # Log successful orchestration
            await event_logger.log_event(
                user_id=None,
                action="orchestrate",
                resource_type="agent",
                resource_id=client_id,
                details={
                    "event_type": event_type,
                    "client_id": client_id,
                    "agent": agent_name,
                    "output": output,
                    "status": "success",
                },
                status="success",
            )

            return {
                "success": True,
                "event_type": event_type,
                "client_id": client_id,
                "agent": agent_name,
                "output": output,
                "error": None,
                "timestamp": timestamp,
            }

        except Exception as e:
            error_msg = str(e)
            logger.error(f"Orchestration failed for {event_type}: {error_msg}")

            # Log error event
            try:
                await event_logger.log_error(
                    user_id=None,
                    resource_type="agent",
                    action="orchestrate",
                    error_message=error_msg,
                    details={
                        "event_type": event_type,
                        "client_id": client_id,
                        "agent": agent_name,
                    },
                )
            except Exception as log_error:
                logger.error(f"Failed to log error event: {str(log_error)}")

            # Return fallback response
            return {
                "success": False,
                "event_type": event_type,
                "client_id": client_id,
                "agent": agent_name,
                "output": {
                    "error": "Orchestration failed",
                    "fallback": True,
                },
                "error": error_msg,
                "timestamp": timestamp,
            }


# Global orchestrator service instance
orchestrator_service = OrchestratorService()
