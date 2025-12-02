"""
Simulated SMS/WhatsApp Communication Client
TODO: REPLACE with Twilio on Day-7
"""

from typing import Dict, Any
from datetime import datetime
import uuid
from app.core.event_logger import event_logger
from app.utils.logger import logger


async def send_sms(to: str, message: str) -> Dict[str, Any]:
    """
    Simulated SMS sending function.
    Logs attempt to Supabase events table and returns mock success.

    Args:
        to: Phone number (E.164 format expected)
        message: Message content

    Returns:
        dict with keys: ok (bool), channel (str), id (str), error (str, optional)
    """
    message_id = str(uuid.uuid4())

    try:
        # Log event to Supabase
        await event_logger.log_event(
            user_id=None,
            action="send_sms",
            resource_type="communication",
            resource_id=message_id,
            details={"to": to, "message": message, "channel": "sms", "simulated": True},
            status="success",
        )

        logger.info(f"[SIMULATED] SMS sent to {to}: {message[:50]}...")

        return {"ok": True, "channel": "sms", "id": message_id}
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Failed to log SMS event: {error_msg}")

        # Try to log error event
        try:
            await event_logger.log_error(
                user_id=None,
                resource_type="communication",
                action="send_sms",
                error_message=error_msg,
                details={"to": to, "channel": "sms"},
            )
        except:
            pass

        return {"ok": False, "channel": "sms", "id": message_id, "error": error_msg}


async def send_whatsapp(to: str, message: str) -> Dict[str, Any]:
    """
    Simulated WhatsApp sending function.
    Logs attempt to Supabase events table and returns mock success.

    Args:
        to: Phone number (E.164 format expected)
        message: Message content

    Returns:
        dict with keys: ok (bool), channel (str), id (str), error (str, optional)
    """
    message_id = str(uuid.uuid4())

    try:
        # Log event to Supabase
        await event_logger.log_event(
            user_id=None,
            action="send_whatsapp",
            resource_type="communication",
            resource_id=message_id,
            details={"to": to, "message": message, "channel": "whatsapp", "simulated": True},
            status="success",
        )

        logger.info(f"[SIMULATED] WhatsApp sent to {to}: {message[:50]}...")

        return {"ok": True, "channel": "whatsapp", "id": message_id}
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Failed to log WhatsApp event: {error_msg}")

        # Try to log error event
        try:
            await event_logger.log_error(
                user_id=None,
                resource_type="communication",
                action="send_whatsapp",
                error_message=error_msg,
                details={"to": to, "channel": "whatsapp"},
            )
        except:
            pass

        return {"ok": False, "channel": "whatsapp", "id": message_id, "error": error_msg}
