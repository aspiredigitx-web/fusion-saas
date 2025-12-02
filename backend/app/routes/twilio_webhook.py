"""
Twilio Webhook Routes
"""

from fastapi import APIRouter, Request, HTTPException, status, Form
from typing import Dict, Any, Optional
import httpx
from twilio.request_validator import RequestValidator
from app.core.config import settings
from app.core.twilio_client import twilio_client
from app.core.event_logger import event_logger
from app.utils.logger import logger

router = APIRouter(prefix="/twilio", tags=["twilio"])


def _validate_twilio_signature(request: Request, form_data: Dict[str, Any]) -> bool:
    """
    Validate Twilio request signature

    Args:
        request: FastAPI request object
        form_data: Form data from request

    Returns:
        True if signature is valid, False otherwise
    """
    try:
        signature = request.headers.get("X-Twilio-Signature")
        if not signature:
            logger.warning("Missing X-Twilio-Signature header")
            return False

        if not settings.TWILIO_AUTH_TOKEN:
            logger.warning("TWILIO_AUTH_TOKEN not set, skipping signature validation")
            return True  # Allow if token not configured (for development)

        validator = RequestValidator(settings.TWILIO_AUTH_TOKEN)

        # Get the full URL
        url = str(request.url)

        # Validate signature
        is_valid = validator.validate(url, form_data, signature)

        if not is_valid:
            logger.warning("Invalid Twilio signature")

        return is_valid
    except Exception as e:
        logger.error(f"Error validating Twilio signature: {str(e)}")
        return False


def _detect_event_type(form_data: Dict[str, Any]) -> str:
    """
    Detect event type from Twilio webhook data

    Args:
        form_data: Form data from Twilio webhook

    Returns:
        Event type string
    """
    call_status = form_data.get("CallStatus", "").lower()
    sms_status = form_data.get("SmsStatus", "")

    if call_status in ["no-answer", "missed", "busy", "failed"]:
        return "lead_recovery"
    elif sms_status:
        return "incoming_sms"
    else:
        return "unknown"


@router.post("/incoming")
async def handle_twilio_webhook(request: Request):
    """
    Handle incoming Twilio webhook (SMS or Voice)

    Validates signature, parses data, calls orchestrator, and sends response
    """
    try:
        # Parse form data
        form_data = await request.form()
        form_dict = dict(form_data)

        # Validate Twilio signature
        if not _validate_twilio_signature(request, form_dict):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Twilio signature",
            )

        # Parse Twilio fields
        from_number = form_dict.get("From", "")
        to_number = form_dict.get("To", "")
        call_status = form_dict.get("CallStatus", "")
        sms_status = form_dict.get("SmsStatus", "")
        body = form_dict.get("Body", "")
        message_sid = form_dict.get("MessageSid", "")
        call_sid = form_dict.get("CallSid", "")
        timestamp = form_dict.get("Timestamp", "")

        logger.info(
            f"Twilio webhook received: From={from_number}, To={to_number}, CallStatus={call_status}, SmsStatus={sms_status}"
        )

        # Detect event type
        event_type = _detect_event_type(form_dict)

        # Normalize to orchestrator format
        payload = {
            "event_type": event_type,
            "client_id": "demo_client",  # TODO: Map phone number to client_id
            "metadata": {
                "from_number": from_number,
                "to_number": to_number,
                "body": body,
                "message_sid": message_sid,
                "call_sid": call_sid,
                "call_status": call_status,
                "sms_status": sms_status,
                "timestamp": timestamp,
                "raw": form_dict,
            },
        }

        # Call orchestrator
        try:
            async with httpx.AsyncClient() as client:
                # Get auth token from request if available
                auth_header = request.headers.get("Authorization")
                headers = {}
                if auth_header:
                    headers["Authorization"] = auth_header

                orchestrator_response = await client.post(
                    f"{str(request.base_url)}api/agents/orchestrate",
                    json=payload,
                    headers=headers,
                    timeout=30.0,
                )

                if orchestrator_response.status_code == 200:
                    ai_output = orchestrator_response.json()
                    logger.info(f"Orchestrator response: {ai_output}")

                    # Extract message from AI output
                    output_data = ai_output.get("output", {})
                    message = output_data.get("message", "Thank you for contacting us.")

                    # Send SMS response via Twilio
                    if twilio_client and from_number:
                        sms_response = twilio_client.send_sms(to=from_number, body=message)

                        if sms_response.get("ok"):
                            logger.info(f"SMS sent successfully: {sms_response.get('sid')}")
                        else:
                            logger.error(f"Failed to send SMS: {sms_response.get('error')}")

                    # Log Twilio event to Supabase
                    await event_logger.log_twilio_event(
                        event_type=event_type,
                        from_number=from_number,
                        to_number=to_number,
                        status="success",
                        metadata=form_dict,
                        ai_output=ai_output,
                    )

                    return {
                        "success": True,
                        "message": "Webhook processed successfully",
                        "ai_response": ai_output,
                    }
                else:
                    error_detail = orchestrator_response.text
                    logger.error(f"Orchestrator error: {error_detail}")

                    # Log error event
                    await event_logger.log_twilio_event(
                        event_type=event_type,
                        from_number=from_number,
                        to_number=to_number,
                        status="error",
                        metadata=form_dict,
                        ai_output={"error": error_detail},
                    )

                    return {
                        "success": False,
                        "message": "Orchestrator error",
                        "error": error_detail,
                    }

        except httpx.TimeoutException:
            logger.error("Orchestrator request timeout")
            return {
                "success": False,
                "message": "Orchestrator timeout",
            }
        except Exception as e:
            logger.error(f"Error calling orchestrator: {str(e)}")
            await event_logger.log_twilio_event(
                event_type=event_type,
                from_number=from_number,
                to_number=to_number,
                status="error",
                metadata=form_dict,
                ai_output={"error": str(e)},
            )
            return {
                "success": False,
                "message": "Internal error",
                "error": str(e),
            }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing Twilio webhook: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Webhook processing failed: {str(e)}",
        )
