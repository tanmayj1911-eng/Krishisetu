"""OTP delivery adapter for passwordless login via email or phone.

Zero-dependency by default, matching upag_service.py's honesty pattern: with
no SMTP or SMS credentials configured, the server still generates a real
one-time code but returns it directly in the API response, clearly labelled
as demo mode, so the prototype stays fully runnable offline for a hackathon
demo. Configure real credentials below to actually deliver messages.
"""
from __future__ import annotations

import json
import os
import smtplib
import ssl
from email.message import EmailMessage
from urllib.request import Request, urlopen


def _send_email(to_address: str, code: str) -> tuple[bool, str]:
    host = os.getenv("SMTP_HOST", "").strip()
    port = int(os.getenv("SMTP_PORT", "587") or 587)
    username = os.getenv("SMTP_USERNAME", "").strip()
    password = os.getenv("SMTP_PASSWORD", "").strip()
    sender = os.getenv("SMTP_FROM", username).strip()
    if not (host and username and password and sender):
        return False, "SMTP_HOST/SMTP_USERNAME/SMTP_PASSWORD not configured"
    message = EmailMessage()
    message["Subject"] = "Your KrishiSetu login code"
    message["From"] = sender
    message["To"] = to_address
    message.set_content(f"Your KrishiSetu one-time login code is {code}. It expires in 5 minutes.")
    try:
        context = ssl.create_default_context()
        with smtplib.SMTP(host, port, timeout=8) as server:
            server.starttls(context=context)
            server.login(username, password)
            server.send_message(message)
        return True, "sent"
    except Exception as exc:  # A demo must stay usable if the mail server is unreachable.
        return False, str(exc)


def _send_sms(to_number: str, code: str) -> tuple[bool, str]:
    """Generic REST adapter: point SMS_API_URL at any gateway (Twilio, MSG91,
    etc.) that accepts a JSON {to, message} POST body plus a bearer token."""
    endpoint = os.getenv("SMS_API_URL", "").strip()
    api_key = os.getenv("SMS_API_KEY", "").strip()
    if not endpoint:
        return False, "SMS_API_URL not configured"
    try:
        body = json.dumps({"to": to_number, "message": f"Your KrishiSetu login code is {code}. It expires in 5 minutes."}).encode("utf-8")
        request = Request(endpoint, data=body, headers={"Content-Type": "application/json", "User-Agent": "KrishiSetu-SIH/1.0"})
        if api_key:
            request.add_header("Authorization", f"Bearer {api_key}")
        with urlopen(request, timeout=8) as response:
            response.read()
        return True, "sent"
    except Exception as exc:
        return False, str(exc)


def dispatch(channel: str, identifier: str, code: str) -> dict:
    """Attempt real delivery; fall back to demo mode (code returned to the
    caller) when no provider is configured."""
    sent, detail = _send_email(identifier, code) if channel == "email" else _send_sms(identifier, code)
    if sent:
        return {"mode": "live", "detail": detail}
    return {"mode": "demo", "detail": detail, "demo_code": code}
