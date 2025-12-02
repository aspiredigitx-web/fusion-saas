"""
Event logger that logs every action to Supabase events table
"""

from typing import Dict, Any, Optional
from datetime import datetime
from app.core.database import db_service
from app.utils.logger import logger
import json


class EventLogger:
    """Log events to Supabase events table"""

    def __init__(self):
        self.db = db_service

    async def log_event(
        self,
        user_id: Optional[str],
        action: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        status: str = "success",
        error_message: Optional[str] = None,
    ) -> bool:
        """
        Log an event to the events table

        Args:
            user_id: ID of the user performing the action
            action: Action performed (create, update, delete, read, etc.)
            resource_type: Type of resource (client, appointment, etc.)
            resource_id: ID of the resource affected
            details: Additional details about the event
            status: Status of the action (success, error, etc.)
            error_message: Error message if status is error

        Returns:
            True if logged successfully, False otherwise
        """
        try:
            event_data = {
                "user_id": user_id,
                "action": action,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "details": json.dumps(details) if details else None,
                "status": status,
                "error_message": error_message,
                "created_at": datetime.utcnow().isoformat(),
            }

            result = self.db.get_table("events").insert(event_data).execute()

            if result.data:
                logger.debug(f"Event logged: {action} on {resource_type}")
                return True
            else:
                logger.warning(f"Failed to log event: {action} on {resource_type}")
                return False

        except Exception as e:
            logger.error(f"Error logging event: {str(e)}")
            # Don't raise exception - event logging should not break the main flow
            return False

    async def log_create(
        self, user_id: str, resource_type: str, resource_id: str, details: Optional[Dict] = None
    ):
        """Log a create action"""
        return await self.log_event(user_id, "create", resource_type, resource_id, details)

    async def log_update(
        self, user_id: str, resource_type: str, resource_id: str, details: Optional[Dict] = None
    ):
        """Log an update action"""
        return await self.log_event(user_id, "update", resource_type, resource_id, details)

    async def log_delete(
        self, user_id: str, resource_type: str, resource_id: str, details: Optional[Dict] = None
    ):
        """Log a delete action"""
        return await self.log_event(user_id, "delete", resource_type, resource_id, details)

    async def log_read(
        self,
        user_id: str,
        resource_type: str,
        resource_id: Optional[str] = None,
        details: Optional[Dict] = None,
    ):
        """Log a read action"""
        return await self.log_event(user_id, "read", resource_type, resource_id, details)

    async def log_error(
        self,
        user_id: Optional[str],
        resource_type: str,
        action: str,
        error_message: str,
        details: Optional[Dict] = None,
    ):
        """Log an error event"""
        return await self.log_event(
            user_id,
            action,
            resource_type,
            None,
            details,
            status="error",
            error_message=error_message,
        )

    async def log_agent_call(
        self,
        event_type: str,
        client_id: str,
        agent: str,
        payload: Dict[str, Any],
        response: Dict[str, Any],
        user_id: Optional[str] = None,
        status: str = "success",
        error_message: Optional[str] = None,
    ) -> bool:
        """
        Log agent call history to Supabase events table

        Args:
            event_type: Type of event that triggered the agent
            client_id: Client ID
            agent: Agent name that was called
            payload: Request payload sent to agent
            response: Response from agent
            user_id: Optional user ID
            status: Status of the call (success, error)
            error_message: Optional error message

        Returns:
            True if logged successfully, False otherwise
        """
        try:
            event_data = {
                "user_id": user_id,
                "action": "agent_call",
                "resource_type": "agent",
                "resource_id": client_id,
                "details": json.dumps(
                    {
                        "event_type": event_type,
                        "client_id": client_id,
                        "agent": agent,
                        "payload": payload,
                        "response": response,
                        "status": status,
                    }
                ),
                "status": status,
                "error_message": error_message,
                "created_at": datetime.utcnow().isoformat(),
            }

            result = self.db.get_table("events").insert(event_data).execute()

            if result.data:
                logger.debug(f"Agent call logged: {agent} for {event_type} on client {client_id}")
                return True
            else:
                logger.warning(f"Failed to log agent call: {agent} for {event_type}")
                return False

        except Exception as e:
            logger.error(f"Error logging agent call: {str(e)}")
            # Don't raise exception - event logging should not break the main flow
            return False

    async def log_twilio_event(
        self,
        event_type: str,
        from_number: str,
        to_number: str,
        status: str,
        metadata: Dict[str, Any],
        ai_output: Dict[str, Any],
    ) -> bool:
        """
        Log Twilio event to Supabase twilio_events table

        Args:
            event_type: Type of event (lead_recovery, incoming_sms, etc.)
            from_number: Phone number that sent the message/call
            to_number: Phone number that received the message/call
            status: Status of the event (success, error)
            metadata: Raw Twilio webhook metadata
            ai_output: AI orchestrator output

        Returns:
            True if logged successfully, False otherwise
        """
        try:
            # Try to insert into twilio_events table, fallback to events table
            twilio_event_data = {
                "event_type": event_type,
                "from_number": from_number,
                "to_number": to_number,
                "status": status,
                "metadata": json.dumps(metadata) if metadata else None,
                "ai_output": json.dumps(ai_output) if ai_output else None,
                "created_at": datetime.utcnow().isoformat(),
            }

            try:
                # Try twilio_events table first
                result = self.db.get_table("twilio_events").insert(twilio_event_data).execute()
                if result.data:
                    logger.debug(
                        f"Twilio event logged to twilio_events: {event_type} from {from_number}"
                    )
                    return True
            except Exception as table_error:
                # If twilio_events table doesn't exist, log to events table
                logger.warning(
                    f"twilio_events table not found, using events table: {str(table_error)}"
                )

                # Log to events table as fallback
                event_data = {
                    "user_id": None,
                    "action": "twilio_webhook",
                    "resource_type": "twilio",
                    "resource_id": from_number,
                    "details": json.dumps(
                        {
                            "event_type": event_type,
                            "from_number": from_number,
                            "to_number": to_number,
                            "status": status,
                            "metadata": metadata,
                            "ai_output": ai_output,
                        }
                    ),
                    "status": status,
                    "error_message": None,
                    "created_at": datetime.utcnow().isoformat(),
                }

                result = self.db.get_table("events").insert(event_data).execute()
                if result.data:
                    logger.debug(
                        f"Twilio event logged to events table: {event_type} from {from_number}"
                    )
                    return True

            logger.warning(f"Failed to log Twilio event: {event_type} from {from_number}")
            return False

        except Exception as e:
            logger.error(f"Error logging Twilio event: {str(e)}")
            # Don't raise exception - event logging should not break the main flow
            return False

    async def log_followup_event(
        self,
        event_type: str,
        lead_id: Optional[str],
        client_id: Optional[str],
        channel: str,
        payload: Dict[str, Any],
        ai_output: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Log follow-up event to Supabase followup_events table

        Args:
            event_type: Type of event (followup_suggest, followup_auto)
            lead_id: Optional lead ID
            client_id: Optional client ID
            channel: Communication channel (sms, etc.)
            payload: Request payload
            ai_output: AI orchestrator output

        Returns:
            True if logged successfully, False otherwise
        """
        try:
            # Try to insert into followup_events table, fallback to events table
            followup_event_data = {
                "event_type": event_type,
                "lead_id": lead_id,
                "client_id": client_id,
                "channel": channel,
                "payload": json.dumps(payload) if payload else None,
                "ai_output": json.dumps(ai_output) if ai_output else None,
                "created_at": datetime.utcnow().isoformat(),
            }

            try:
                # Try followup_events table first
                result = self.db.get_table("followup_events").insert(followup_event_data).execute()
                if result.data:
                    logger.debug(
                        f"Follow-up event logged to followup_events: {event_type} for lead {lead_id}"
                    )
                    return True
            except Exception as table_error:
                # If followup_events table doesn't exist, log to events table
                logger.warning(
                    f"followup_events table not found, using events table: {str(table_error)}"
                )

                # Log to events table as fallback
                event_data = {
                    "user_id": None,
                    "action": "followup_event",
                    "resource_type": "followup",
                    "resource_id": lead_id or client_id or "unknown",
                    "details": json.dumps(
                        {
                            "event_type": event_type,
                            "lead_id": lead_id,
                            "client_id": client_id,
                            "channel": channel,
                            "payload": payload,
                            "ai_output": ai_output,
                        }
                    ),
                    "status": "success",
                    "error_message": None,
                    "created_at": datetime.utcnow().isoformat(),
                }

                result = self.db.get_table("events").insert(event_data).execute()
                if result.data:
                    logger.debug(
                        f"Follow-up event logged to events table: {event_type} for lead {lead_id}"
                    )
                    return True

            logger.warning(f"Failed to log follow-up event: {event_type} for lead {lead_id}")
            return False

        except Exception as e:
            logger.error(f"Error logging follow-up event: {str(e)}")
            # Don't raise exception - event logging should not break the main flow
            return False


# Global event logger instance
event_logger = EventLogger()
