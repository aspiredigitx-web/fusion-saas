"""
Email Client using Resend API
"""

import requests
import time
from typing import Optional, Dict, Any
from app.core.config import settings
from app.utils.logger import logger


class EmailClient:
    """Email client using Resend API with retry logic"""

    def __init__(self):
        self.api_key = settings.RESEND_API_KEY
        self.base_url = "https://api.resend.com"
        self.max_retries = 3

        if not self.api_key:
            raise ValueError("RESEND_API_KEY is not set in environment variables")

    def _make_request(
        self, endpoint: str, data: Dict[str, Any], retry_count: int = 0
    ) -> Dict[str, Any]:
        """
        Make HTTP request with exponential backoff retry logic

        Args:
            endpoint: API endpoint path
            data: Request payload
            retry_count: Current retry attempt

        Returns:
            Response dict with success status and data/error
        """
        url = f"{self.base_url}/{endpoint}"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}

        try:
            response = requests.post(url, json=data, headers=headers, timeout=10)

            if response.status_code == 200:
                return {"ok": True, "data": response.json(), "status_code": response.status_code}
            elif (
                response.status_code in [429, 500, 502, 503, 504] and retry_count < self.max_retries
            ):
                # Exponential backoff: 1s, 2s, 4s
                wait_time = 2**retry_count
                logger.warning(
                    f"Resend API error {response.status_code}, retrying in {wait_time}s (attempt {retry_count + 1}/{self.max_retries})"
                )
                time.sleep(wait_time)
                return self._make_request(endpoint, data, retry_count + 1)
            else:
                error_data = response.json() if response.content else {}
                return {
                    "ok": False,
                    "error": error_data.get("message", f"HTTP {response.status_code}"),
                    "status_code": response.status_code,
                    "data": error_data,
                }
        except requests.exceptions.Timeout:
            if retry_count < self.max_retries:
                wait_time = 2**retry_count
                logger.warning(
                    f"Resend API timeout, retrying in {wait_time}s (attempt {retry_count + 1}/{self.max_retries})"
                )
                time.sleep(wait_time)
                return self._make_request(endpoint, data, retry_count + 1)
            return {"ok": False, "error": "Request timeout after retries", "status_code": None}
        except requests.exceptions.RequestException as e:
            if retry_count < self.max_retries:
                wait_time = 2**retry_count
                logger.warning(
                    f"Resend API request error: {str(e)}, retrying in {wait_time}s (attempt {retry_count + 1}/{self.max_retries})"
                )
                time.sleep(wait_time)
                return self._make_request(endpoint, data, retry_count + 1)
            return {"ok": False, "error": str(e), "status_code": None}

    def send_email(
        self, subject: str, to: str, html_body: str, text_body: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send email via Resend API

        Args:
            subject: Email subject
            to: Recipient email address
            html_body: HTML email body
            text_body: Optional plain text body

        Returns:
            dict with keys: ok (bool), id (str, optional), error (str, optional)
        """
        if not self.api_key:
            return {"ok": False, "error": "RESEND_API_KEY not configured"}

        # Use default from address (Resend requires verified domain)
        # For now, use a placeholder - in production this should be from settings
        from_email = "onboarding@resend.dev"  # Resend default test domain

        payload = {"from": from_email, "to": [to], "subject": subject, "html": html_body}

        if text_body:
            payload["text"] = text_body

        result = self._make_request("emails", payload)

        if result["ok"]:
            email_id = result.get("data", {}).get("id", "unknown")
            logger.info(f"Email sent successfully to {to}: {email_id}")
            return {"ok": True, "id": email_id}
        else:
            error_msg = result.get("error", "Unknown error")
            logger.error(f"Failed to send email to {to}: {error_msg}")
            return {"ok": False, "error": error_msg}


# Global email client instance
email_client = EmailClient()
