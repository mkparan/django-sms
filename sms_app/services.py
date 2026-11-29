import json
import os
import re
from base64 import b64encode
from http.client import HTTPException, HTTPSConnection
from urllib.parse import urlencode


def submit_sms(phone_number, message):
    """Submit one SMS through the configured provider."""
    provider = os.environ.get("SMS_PROVIDER", "twilio").strip().lower()
    if provider == "philsms":
        return submit_with_philsms(phone_number, message)
    if provider == "twilio":
        return submit_with_twilio(phone_number, message)
    if provider == "simgate":
        return submit_with_simgate(phone_number, message)
    return "SMS sending is unavailable. Set SMS_PROVIDER to simgate, philsms, or twilio."


def submit_with_simgate(phone_number, message):
    api_key = os.environ.get("SIMGATE_API_KEY", "").strip()
    device_id = os.environ.get("SIMGATE_DEVICE_ID", "").strip()
    if not api_key or not device_id:
        return "Add SIMGATE_API_KEY and SIMGATE_DEVICE_ID to .env, then restart Django."

    uncertain = "Could not confirm submission. Check SimGate before retrying."
    payload = json.dumps({
        "deviceId": device_id,
        "phoneNumber": phone_number,
        "message": message,
    })
    connection = HTTPSConnection("api.simgate.app", timeout=10)
    try:
        connection.request(
            "POST",
            "/v1/sms/send",
            body=payload,
            headers={"x-api-key": api_key, "Content-Type": "application/json"},
        )
        with connection.getresponse() as response:
            if response.status == 401:
                return "SimGate rejected the API key. Check SIMGATE_API_KEY in .env and restart Django."
            if response.status == 404:
                return "SimGate could not find the device. Check SIMGATE_DEVICE_ID against your paired phone."
            if response.status == 403:
                return "SimGate denied the request. Check your account permissions and remaining SMS quota."
            if response.status == 429:
                return "SimGate is receiving too many requests. Wait a moment before trying again."
            if 400 <= response.status < 500:
                return "SimGate rejected the request. Check your API key, device ID, and plan quota."
            if response.status not in (200, 202):
                return uncertain
            result = json.loads(response.read())
    except (OSError, HTTPException, ValueError):
        return uncertain
    finally:
        connection.close()

    if isinstance(result, dict) and result.get("success") is True and result.get("messageId"):
        return None
    return uncertain


def submit_with_philsms(phone_number, message):
    token = os.environ.get("PHILSMS_API_TOKEN", "").strip()
    sender = os.environ.get("PHILSMS_SENDER_ID", "").strip()
    if not token or not sender:
        return "SMS sending is unavailable until PhilSMS is configured."
    if not re.fullmatch(r"\+639[0-9]{9}", phone_number):
        return "PhilSMS requires a Philippine mobile number in +639 format."

    uncertain = "Could not confirm submission. Check PhilSMS reports before retrying."
    rejected = "PhilSMS rejected the request. Check the recipient, sender ID, and account credits."
    payload = json.dumps({
        "recipient": phone_number[1:],
        "sender_id": sender,
        "type": "plain" if message.isascii() else "unicode",
        "message": message,
    })
    connection = HTTPSConnection("app.philsms.com", timeout=10)
    try:
        connection.request(
            "POST",
            "/api/v3/sms/send",
            body=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        with connection.getresponse() as response:
            if 400 <= response.status < 500:
                return rejected
            if not 200 <= response.status < 300:
                return uncertain
            result = json.loads(response.read())
    except (OSError, HTTPException, ValueError):
        return uncertain
    finally:
        connection.close()

    if isinstance(result, dict):
        if result.get("status") == "success" and result.get("data"):
            return None
        if result.get("status") == "error":
            return rejected
    return uncertain


def submit_with_twilio(phone_number, message):
    """Submit one SMS to Twilio and return any error to show on the form."""
    account_sid = os.environ.get("TWILIO_ACCOUNT_SID", "").strip()
    key_sid = os.environ.get("TWILIO_API_KEY_SID", "").strip()
    key_secret = os.environ.get("TWILIO_API_KEY_SECRET", "").strip()
    sender = os.environ.get("TWILIO_FROM", "").strip()
    if not all((account_sid, key_sid, key_secret, sender)):
        return "SMS sending is unavailable until Twilio is configured."

    credentials = b64encode(f"{key_sid}:{key_secret}".encode()).decode("ascii")
    payload = urlencode({"To": phone_number, "From": sender, "Body": message})
    connection = HTTPSConnection("api.twilio.com", timeout=10)
    try:
        connection.request(
            "POST",
            f"/2010-04-01/Accounts/{account_sid}/Messages.json",
            body=payload,
            headers={
                "Authorization": f"Basic {credentials}",
                "Content-Type": "application/x-www-form-urlencoded",
            },
        )
        with connection.getresponse() as response:
            status = response.status
    except (OSError, HTTPException):
        return "Could not confirm submission. Check Twilio's message logs before retrying."
    finally:
        connection.close()

    if status == 201:
        return None
    if 400 <= status < 500:
        return "Twilio rejected the request. Check the recipient and Twilio settings."
    return "Could not confirm submission. Check Twilio's message logs before retrying."
