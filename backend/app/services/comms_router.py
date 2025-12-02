"""
Communication Router - Routes messages to appropriate channels with fallback logic
"""

from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from app.core.email_client import email_client
from app.core.sim_comm_client import send_sms, send_whatsapp
from app.core.database import db_service
from app.core.event_logger import event_logger
from app.utils.logger import logger


class CommsRouter:
    """Router for sending messages across different channels with fallback"""

    def __init__(self):
        self.db = db_service
        self.cooldown_hours = 24  # Cooldown period in hours

    async def _check_cooldown(self, contact_id: str) -> tuple:
        """
        Check if contact is in cooldown period

        Args:
            contact_id: Contact identifier (phone or email)

        Returns:
            tuple (in_cooldown: bool, last_contact_time: Optional[datetime])
        """
        try:
            # Query events table for last contact
            # Simplified query - get all communication events and filter in Python
            result = (
                self.db.get_table("events")
                .select("created_at,details")
                .eq("resource_type", "communication")
                .order("created_at", desc=True)
                .limit(100)
                .execute()
            )

            if result.data:
                for event in result.data:
                    details = event.get("details")
                    if isinstance(details, str):
                        import json

                        try:
                            details = json.loads(details)
                        except:
                            continue

                    if details and details.get("to") == contact_id:
                        last_contact_str = event.get("created_at")
                        if last_contact_str:
                            try:
                                last_contact = datetime.fromisoformat(
                                    last_contact_str.replace("Z", "+00:00")
                                )
                                cooldown_until = last_contact + timedelta(hours=self.cooldown_hours)
                                now = datetime.utcnow()

                                if now < cooldown_until:
                                    return (True, last_contact)
                                break  # Found most recent, no cooldown
                            except:
                                continue

            return (False, None)
        except Exception as e:
            logger.warning(f"Error checking cooldown for {contact_id}: {str(e)}")
            # On error, allow sending (fail open)
            return (False, None)

    async def _record_attempt(
        self,
        channel: str,
        to: str,
        success: bool,
        error: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """Record communication attempt in events table"""
        try:
            await event_logger.log_event(
                user_id=None,
                action=f"send_{channel}",
                resource_type="communication",
                resource_id=None,
                details={
                    "to": to,
                    "channel": channel,
                    "success": success,
                    "error": error,
                    **({} if metadata is None else metadata),
                },
                status="success" if success else "error",
                error_message=error,
            )
        except Exception as e:
            logger.error(f"Failed to record communication attempt: {str(e)}")

    async def send_message(
        self, channel: str, to: str, message: str, subject: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send message via specified channel with fallback logic

        Args:
            channel: "sms", "whatsapp", or "email"
            to: Recipient (phone number or email)
            message: Message content
            subject: Optional subject (for email)

        Returns:
            dict with keys: ok (bool), channel (str), id (str, optional), error (str, optional), attempts (list)
        """
        attempts = []
        result = None

        # Check cooldown
        in_cooldown, last_contact = await self._check_cooldown(to)
        if in_cooldown:
            error_msg = f"Contact {to} is in cooldown period (last contact: {last_contact})"
            logger.info(error_msg)
            await self._record_attempt(channel, to, False, error_msg, {"cooldown": True})
            return {
                "ok": False,
                "channel": channel,
                "error": error_msg,
                "attempts": attempts,
                "cooldown": True,
            }

        # Primary attempt
        try:
            if channel == "email":
                result = email_client.send_email(
                    subject=subject or "Message",
                    to=to,
                    html_body=f"<p>{message}</p>",
                    text_body=message,
                )
            elif channel == "sms":
                result = await send_sms(to, message)
            elif channel == "whatsapp":
                result = await send_whatsapp(to, message)
            else:
                return {
                    "ok": False,
                    "channel": channel,
                    "error": f"Unsupported channel: {channel}",
                    "attempts": [],
                }

            attempts.append(
                {
                    "channel": channel,
                    "success": result.get("ok", False),
                    "error": result.get("error"),
                    "id": result.get("id"),
                }
            )

            await self._record_attempt(channel, to, result.get("ok", False), result.get("error"))

            if result.get("ok"):
                return {
                    "ok": True,
                    "channel": channel,
                    "id": result.get("id"),
                    "attempts": attempts,
                }
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error sending {channel} to {to}: {error_msg}")
            attempts.append({"channel": channel, "success": False, "error": error_msg})
            await self._record_attempt(channel, to, False, error_msg)

        # Fallback logic
        if channel == "sms":
            # Try WhatsApp
            logger.info(f"SMS failed for {to}, trying WhatsApp fallback")
            try:
                result = await send_whatsapp(to, message)
                attempts.append(
                    {
                        "channel": "whatsapp",
                        "success": result.get("ok", False),
                        "error": result.get("error"),
                        "id": result.get("id"),
                    }
                )
                await self._record_attempt(
                    "whatsapp", to, result.get("ok", False), result.get("error"), {"fallback": True}
                )

                if result.get("ok"):
                    return {
                        "ok": True,
                        "channel": "whatsapp",
                        "id": result.get("id"),
                        "attempts": attempts,
                        "fallback": True,
                    }
            except Exception as e:
                error_msg = str(e)
                attempts.append({"channel": "whatsapp", "success": False, "error": error_msg})
                await self._record_attempt("whatsapp", to, False, error_msg, {"fallback": True})

        # Final fallback: email (if not already email)
        if channel != "email":
            logger.info(f"All messaging channels failed for {to}, trying email fallback")
            try:
                # Extract email from phone if possible, or use a default pattern
                email_to = to if "@" in to else f"{to.replace('+', '')}@example.com"
                result = email_client.send_email(
                    subject=subject or "Message",
                    to=email_to,
                    html_body=f"<p>{message}</p>",
                    text_body=message,
                )
                attempts.append(
                    {
                        "channel": "email",
                        "success": result.get("ok", False),
                        "error": result.get("error"),
                        "id": result.get("id"),
                    }
                )
                await self._record_attempt(
                    "email",
                    email_to,
                    result.get("ok", False),
                    result.get("error"),
                    {"fallback": True},
                )

                if result.get("ok"):
                    return {
                        "ok": True,
                        "channel": "email",
                        "id": result.get("id"),
                        "attempts": attempts,
                        "fallback": True,
                    }
            except Exception as e:
                error_msg = str(e)
                attempts.append({"channel": "email", "success": False, "error": error_msg})
                await self._record_attempt("email", to, False, error_msg, {"fallback": True})

        # All attempts failed
        return {
            "ok": False,
            "channel": channel,
            "error": "All communication channels failed",
            "attempts": attempts,
        }


# Global comms router instance
comms_router = CommsRouter()
