"""
Exotel Webhook Handler logic.
Replaces the simplistic API router with robust schema-driven handlers.
"""
from loguru import logger
import httpx
import os
from fastapi import APIRouter, Request, BackgroundTasks
from fastapi.responses import PlainTextResponse

from fieldpulse.telephony.exoml import ExoMLResponse, ExoMLPlay, ExoMLRecord, ExoMLRedirect
from fieldpulse.telephony.audio import CallAudioProcessor
from echoroom.core.config import get_settings

class ExotelWebhookHandler:
    def __init__(self):
        self.audio_processor = CallAudioProcessor()
        self.exotel_sid = os.getenv("EXOTEL_SID", "mock_sid")
        self.exotel_token = os.getenv("EXOTEL_API_TOKEN", "mock_token")
        self.exotel_key = os.getenv("EXOTEL_API_KEY", "mock_key")

    async def handle_inbound_call(self, form_data: dict) -> ExoMLResponse:
        """
        POST /webhook/inbound
        Response: ExoML to greet + record farmer's speech.
        """
        caller = form_data.get("From", "unknown")
        logger.info(f"Incoming call from {caller}")
        
        greeting_url = "https://fieldpulse-assets.s3.ap-south-1.amazonaws.com/greetings/hindi_prompt_v1.wav"
        
        return ExoMLResponse(elements=[
            ExoMLPlay(url=greeting_url, loop=1),
            ExoMLRecord(
                action="/v1/exotel/webhook/recording_complete",
                method="POST",
                max_length=30,
                finish_on_key="#",
                play_beep=True,
                transcribe=False
            )
        ])

    async def handle_recording_complete(self, form_data: dict, background_tasks: BackgroundTasks) -> ExoMLResponse:
        """
        POST /webhook/recording_complete
        1. Download audio.
        2. Convert to ASR format.
        3. Dispatch to background.
        4. Return Hold ExoML.
        """
        call_sid = form_data.get("CallSid")
        caller = form_data.get("From")
        recording_url = form_data.get("RecordingUrl")
        
        logger.info(f"Received recording for {call_sid}: {recording_url}")
        
        # MOCK DISPATCH:
        # background_tasks.add_task(self._process_call_background, call_sid, recording_url)
        
        hold_music = "https://fieldpulse-assets.s3.ap-south-1.amazonaws.com/holding/tractor_idling.wav"
        
        # We redirect to a waiting loop endpoint to keep the call alive if processing takes long
        return ExoMLResponse(elements=[
            ExoMLPlay(url=hold_music, loop=1),
            ExoMLRedirect(url="/v1/exotel/webhook/waiting", method="POST")
        ])

    async def handle_call_complete(self, form_data: dict):
        """
        POST /webhook/call_complete
        Log the analytics.
        """
        call_sid = form_data.get("CallSid")
        duration = form_data.get("DialCallDuration")
        status = form_data.get("Status")
        logger.info(f"Call {call_sid} completed. Duration: {duration}s, Status: {status}")

    async def deliver_response(self, call_sid: str, response_audio_url: str):
        """
        Use Exotel REST API to play audio to the ongoing call.
        """
        url = f"https://api.exotel.com/v1/Accounts/{self.exotel_sid}/Calls/{call_sid}.json"
        
        logger.info(f"Redirecting live call {call_sid} to play response: {response_audio_url}")
        
        # In Exotel, to redirect a live call to a new TwiML/ExoML:
        # We host an endpoint that returns the ExoMLPlay for this response_audio_url
        # Then we hit Exotel's REST API to Redirect the CallSid to that endpoint.
        
        payload = {
            "Url": f"http://fieldpulse.agentos.local/v1/exotel/play_endpoint?audio_url={response_audio_url}"
        }
        
        # MOCK REQUEST
        # async with httpx.AsyncClient() as client:
        #     resp = await client.post(url, data=payload, auth=(self.exotel_key, self.exotel_token))
        #     resp.raise_for_status()

# -------------------------------------------------------------------
# FastAPI Router Binding
# -------------------------------------------------------------------

router = APIRouter(prefix="/v1/exotel/webhook", tags=["Telephony Webhooks"])
handler = ExotelWebhookHandler()

@router.post("/inbound")
async def inbound(request: Request):
    form = await request.form()
    exoml = await handler.handle_inbound_call(dict(form))
    return PlainTextResponse(content=exoml.to_xml(), media_type="application/xml")

@router.post("/recording_complete")
async def recording_complete(request: Request, bg_tasks: BackgroundTasks):
    form = await request.form()
    exoml = await handler.handle_recording_complete(dict(form), bg_tasks)
    return PlainTextResponse(content=exoml.to_xml(), media_type="application/xml")

@router.post("/call_complete")
async def call_complete(request: Request):
    form = await request.form()
    await handler.handle_call_complete(dict(form))
    return PlainTextResponse(content="ok", media_type="text/plain")

@router.post("/waiting")
async def waiting_loop():
    hold_music = "https://fieldpulse-assets.s3.ap-south-1.amazonaws.com/holding/tractor_idling.wav"
    exoml = ExoMLResponse(elements=[
        ExoMLPlay(url=hold_music, loop=1),
        ExoMLRedirect(url="/v1/exotel/webhook/waiting", method="POST")
    ])
    return PlainTextResponse(content=exoml.to_xml(), media_type="application/xml")

@router.post("/play_endpoint")
async def play_endpoint(audio_url: str):
    exoml = ExoMLResponse(elements=[ExoMLPlay(url=audio_url, loop=1)])
    return PlainTextResponse(content=exoml.to_xml(), media_type="application/xml")
