"""
Exotel Webhook Receiver.
Handles the high-speed telephony state machine.
SLA: All responses must be < 3 seconds to avoid Exotel timeouts.
"""
from fastapi import APIRouter, Request, BackgroundTasks
from fastapi.responses import PlainTextResponse
from loguru import logger
import urllib.parse

from echoroom.core.config import get_settings
# from fieldpulse.pipelines.inbound_graph import orchestrate_inbound_call

router = APIRouter(prefix="/v1/exotel", tags=["Telephony"])

@router.post("/incoming")
async def handle_incoming_call(request: Request):
    """
    Step 1: The phone rings. Exotel hits this endpoint.
    We must respond immediately with ExoML to ask the farmer what they need.
    """
    form_data = await request.form()
    caller = form_data.get("From", "unknown")
    logger.info(f"Incoming call from {caller}")
    
    # ExoML TwiML-equivalent
    # We play a pre-recorded greeting: "Bol bhai, kya baat hai? Apni fasal aur jagah batao."
    # Then we record their response.
    # The action URL is where Exotel will send the recording.
    
    # Note: Using absolute URLs for audio files in a real deployment
    GREETING_AUDIO = "https://fieldpulse-assets.s3.ap-south-1.amazonaws.com/greetings/hindi_prompt_v1.wav"
    
    exoml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Gather action="/v1/exotel/recording" method="POST" numDigits="1" timeout="5">
        <Play>{GREETING_AUDIO}</Play>
    </Gather>
    <Record action="/v1/exotel/recording" method="POST" maxLength="30" playBeep="true" />
</Response>"""
    
    return PlainTextResponse(content=exoml, media_type="application/xml")

@router.post("/recording")
async def handle_recording(request: Request, background_tasks: BackgroundTasks):
    """
    Step 2: Exotel sends us the URL of what the farmer said.
    Because LLM synthesis (ASR -> Decision -> TTS) takes 5-15 seconds,
    we must immediately return ExoML to play hold music, and kick the processing to the background.
    """
    form_data = await request.form()
    call_sid = form_data.get("CallSid")
    caller = form_data.get("From")
    recording_url = form_data.get("RecordingUrl")
    
    logger.info(f"Received recording for Call {call_sid} from {caller}: {recording_url}")
    
    if recording_url:
        # 1. Dispatch the heavy LangGraph pipeline to the background.
        # It will process the audio, generate the TTS, and then use Exotel's 
        # REST API to redirect this live CallSid to the final playback URL.
        # background_tasks.add_task(orchestrate_inbound_call, call_sid, caller, recording_url)
        pass
        
    # 2. Immediately return "Holding" ExoML to keep the line alive
    HOLD_AUDIO = "https://fieldpulse-assets.s3.ap-south-1.amazonaws.com/holding/tractor_idling.wav"
    
    exoml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Play>{HOLD_AUDIO}</Play>
    <Redirect method="POST">/v1/exotel/recording_wait?attempt=1</Redirect>
</Response>"""

    return PlainTextResponse(content=exoml, media_type="application/xml")

@router.post("/recording_wait")
async def handle_recording_wait(request: Request):
    """
    Step 3: If the background task hasn't redirected the call yet, keep looping the hold music.
    """
    HOLD_AUDIO = "https://fieldpulse-assets.s3.ap-south-1.amazonaws.com/holding/tractor_idling.wav"
    
    exoml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Play>{HOLD_AUDIO}</Play>
    <Redirect method="POST">/v1/exotel/recording_wait?attempt=2</Redirect>
</Response>"""

    return PlainTextResponse(content=exoml, media_type="application/xml")

@router.post("/play_result")
async def play_final_result(request: Request):
    """
    Step 4: The background task uses the Exotel REST API to redirect the call HERE.
    We read the generated TTS url from the query params and play it.
    """
    tts_url = request.query_params.get("tts_url")
    
    exoml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Play>{tts_url}</Play>
    <Hangup/>
</Response>"""

    return PlainTextResponse(content=exoml, media_type="application/xml")
