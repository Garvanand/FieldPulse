"""
Schemas for Exotel Webhooks and AgentOS integrations.
"""
from typing import Optional, List
from pydantic import BaseModel, HttpUrl

class ExotelIncomingWebhook(BaseModel):
    CallSid: str
    From: str               # Farmer's phone number
    To: str                 # Our Exotel number
    Direction: str          # incoming
    CallType: str           # call
    DialWhomNumber: str

class ExotelRecordingWebhook(BaseModel):
    CallSid: str
    From: str
    To: str
    RecordingUrl: HttpUrl   # URL to the audio the farmer spoke
    Digits: Optional[str] = None # If any DTMF digits were pressed

class OutbreakAlertPayload(BaseModel):
    alert_id: str
    crop: str
    symptom: str
    severity: str
    affected_radius_km: int
    lat: float
    lon: float
    recommended_action: str
