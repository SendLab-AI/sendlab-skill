import os
import uuid
from typing import Literal

from flask import Flask, request
from pydantic import BaseModel, Field, ValidationError
from twilio.request_validator import RequestValidator
from twilio.rest import Client

app = Flask(__name__)
client = Client(os.environ["TWILIO_ACCOUNT_SID"], os.environ["TWILIO_AUTH_TOKEN"])
STATUS_URL = "https://app.example.com/twilio/status"
E164 = r"^\+[1-9]\d{6,14}$"


class Notification(BaseModel):
    phone: str = Field(pattern=E164)
    text: str = Field(min_length=1, max_length=1600)
    appointment_id: int = Field(gt=0)


class StatusCallback(BaseModel):
    MessageSid: str = Field(pattern=r"^(SM|MM)[0-9a-f]{32}$")
    MessageStatus: Literal[
        "accepted", "scheduled", "queued", "sending", "sent", "delivered", "undelivered", "failed", "read", "canceled"
    ]
    To: str = Field(pattern=E164)


def notify(phone: str, text: str, appointment_id: int) -> str:
    """Send an appointment notification. Returns the provider message id."""
    n = Notification(phone=phone, text=text, appointment_id=appointment_id)
    for attempt in range(3):
        try:
            msg = client.messages.create(
                messaging_service_sid=os.environ["TWILIO_MESSAGING_SERVICE_SID"],
                to=n.phone,
                body=n.text,
                status_callback=STATUS_URL,
            )
            save_message(n.appointment_id, msg.sid, "queued", str(uuid.uuid4()))
            return msg.sid
        except Exception:
            if attempt == 2:
                raise


@app.post("/twilio/status")
def twilio_status():
    validator = RequestValidator(os.environ["TWILIO_AUTH_TOKEN"])
    if not validator.validate(request.url, request.form, request.headers.get("X-Twilio-Signature", "")):
        return "", 403
    try:
        callback = StatusCallback.model_validate(request.form.to_dict())
    except ValidationError:
        return "", 400
    update_status(callback.MessageSid, callback.MessageStatus)
    if callback.MessageStatus in ("failed", "undelivered"):
        flag_bad_number(callback.To)
    return "", 204


def save_message(appointment_id, sid, status, attempt_id): ...
def update_status(sid, status): ...
def flag_bad_number(phone): ...
