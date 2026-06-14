"""
Outbound Call Engine for Exotel.
"""
import os
import httpx
from typing import Literal, List, Dict
from loguru import logger
from pydantic import BaseModel
import asyncio

class OutboundCallResult(BaseModel):
    success: bool
    call_sid: str = ""
    error_msg: str = ""

class ScheduledCallBatch(BaseModel):
    batch_id: str
    total_calls: int
    estimated_duration_seconds: int

class OutboundCallEngine:
    def __init__(self):
        self.exotel_sid = os.getenv("EXOTEL_SID", "mock_sid")
        self.exotel_token = os.getenv("EXOTEL_API_TOKEN", "mock_token")
        self.exotel_key = os.getenv("EXOTEL_API_KEY", "mock_key")
        self.from_number = os.getenv("EXOTEL_VN", "080XXXXX")

    async def make_outbound_call(
        self,
        phone_number: str,
        message_audio_url: str,
        call_type: Literal["price_alert", "outbreak_alert", "weather_alert", "harvest_window"]
    ) -> OutboundCallResult:
        """
        Dispatches an outbound call via Exotel.
        If they don't pick up, we rely on Exotel callback logic or custom retry logic.
        """
        logger.info(f"Initiating {call_type} outbound call to {phone_number}...")
        
        api_url = f"https://api.exotel.com/v1/Accounts/{self.exotel_sid}/Calls/connect.json"
        
        # The URL points back to our webhook so Exotel knows what to play when they answer
        # We reuse the play_endpoint we created in webhook_handler
        play_url = f"http://fieldpulse.agentos.local/v1/exotel/webhook/play_endpoint?audio_url={message_audio_url}"
        
        payload = {
            "From": self.from_number,
            "To": phone_number,
            "CallerId": self.from_number,
            "Url": play_url,
            "StatusCallback": "http://fieldpulse.agentos.local/v1/exotel/webhook/call_complete"
        }
        
        # MOCK IMPLEMENTATION
        # async with httpx.AsyncClient() as client:
        #     resp = await client.post(api_url, data=payload, auth=(self.exotel_key, self.exotel_token))
        #     data = resp.json()
        
        return OutboundCallResult(
            success=True,
            call_sid="mock_outbound_sid_123"
        )

    async def schedule_outbound_calls(
        self,
        farmer_ids: List[str],
        alert_type: str,
        alert_context: Dict
    ) -> ScheduledCallBatch:
        """
        Schedule batch of outbound calls.
        Rate limit: 10 calls/minute per Exotel account (free tier) -> 6-second delay between calls.
        """
        batch_id = f"batch_{alert_type}_{len(farmer_ids)}"
        logger.info(f"Scheduling {len(farmer_ids)} calls for {batch_id}. Respecting 6s Exotel rate limits.")
        
        # In a real Celery environment, we would dispatch a chain of Celery tasks with countdown delays.
        # e.g., for i, farmer_id in enumerate(farmer_ids):
        #           dispatch_call.apply_async((farmer_id, alert_url), countdown=i * 6)
        
        estimated_seconds = len(farmer_ids) * 6
        
        return ScheduledCallBatch(
            batch_id=batch_id,
            total_calls=len(farmer_ids),
            estimated_duration_seconds=estimated_seconds
        )
