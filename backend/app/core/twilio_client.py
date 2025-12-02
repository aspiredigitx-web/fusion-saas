"""
Twilio Client for SMS and Voice
"""

import time
from typing import Dict, Any, Optional
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from app.core.config import settings
from app.utils.logger import logger


class TwilioClient:
    """Twilio client for sending SMS with retry logic"""

    def __init__(self):
        self.account_sid = settings.TWILIO_ACCOUNT_SID
        self.auth_token = settings.TWILIO_AUTH_TOKEN
        self.phone_number = settings.TWILIO_PHONE_NUMBER
        self.max_retries = 3

        if not self.account_sid or not self.auth_token:
            raise ValueError("TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN must be set")

        try:
            self.client = Client(self.account_sid, self.auth_token)
            logger.info("Twilio client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Twilio client: {str(e)}")
            raise

    def send_sms(self, to: str, body: str, retry_count: int = 0) -> Dict[str, Any]:
        """
        Send SMS via Twilio with retry logic

        Args:
            to: Recipient phone number (E.164 format)
            body: Message body
            retry_count: Current retry attempt

        Returns:
            dict with keys: ok (bool), sid (str, optional), error (str, optional)
        """
        if not self.client:
            return {"ok": False, "error": "Twilio client not initialized"}

        try:
            message = self.client.messages.create(body=body, from_=self.phone_number, to=to)

            logger.info(f"SMS sent successfully to {to}: {message.sid}")
            return {"ok": True, "sid": message.sid, "status": message.status}

        except TwilioRestException as e:
            # Retry on rate limit or server errors
            if e.status in [429, 500, 502, 503, 504] and retry_count < self.max_retries:
                wait_time = 2**retry_count  # Exponential backoff: 1s, 2s, 4s
                logger.warning(
                    f"Twilio error {e.status}, retrying in {wait_time}s (attempt {retry_count + 1}/{self.max_retries})"
                )
                time.sleep(wait_time)
                return self.send_sms(to, body, retry_count + 1)
            else:
                error_msg = f"Twilio error {e.status}: {e.msg}"
                logger.error(f"Failed to send SMS to {to}: {error_msg}")
                return {"ok": False, "error": error_msg, "status_code": e.status}

        except Exception as e:
            error_msg = str(e)
            logger.error(f"Unexpected error sending SMS to {to}: {error_msg}")

            # Retry on network errors
            if retry_count < self.max_retries:
                wait_time = 2**retry_count
                logger.warning(
                    f"Network error, retrying in {wait_time}s (attempt {retry_count + 1}/{self.max_retries})"
                )
                time.sleep(wait_time)
                return self.send_sms(to, body, retry_count + 1)

            return {"ok": False, "error": error_msg}


# Global Twilio client instance
try:
    twilio_client = TwilioClient()
except Exception as e:
    logger.warning(f"Twilio client not available: {str(e)}")
    twilio_client = None
