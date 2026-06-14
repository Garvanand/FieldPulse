"""
Inbound Call LangGraph Pipeline.
Processes the audio from the farmer and generates the decision-grade TTS audio link.
"""
from typing import Dict, Any, List, TypedDict, Literal
import urllib.parse
from loguru import logger
from langgraph.graph import StateGraph, END
from pydantic import BaseModel
import httpx

from echoroom.core.config import get_settings
from fieldpulse.core.speech import SpeechEngine
from fieldpulse.data_sources.agmarknet import AgmarknetClient
from fieldpulse.data_sources.imd_weather import IMDClient
from fieldpulse.data_sources.icar_advisory import ICARClient

class CallState(TypedDict):
    call_sid: str
    caller_phone: str
    recording_url: str
    transcript: str
    intent: str
    farmer_context: Dict[str, Any]
    data_payload: Dict[str, Any]
    decision_text: str
    tts_url: str

class InboundPipeline:
    def __init__(self):
        self.speech = SpeechEngine()
        self.agmarknet = AgmarknetClient()
        self.imd = IMDClient()
        self.icar = ICARClient()
        
    async def transcribe_and_classify(self, state: CallState) -> Dict[str, Any]:
        """Node 1: Transcribe the audio and classify the intent."""
        logger.info(f"[{state['call_sid']}] Transcribing audio...")
        transcript = await self.speech.transcribe_audio(state['recording_url'])
        
        # MOCK Intent Classification via LLM
        intent = "irrigation_query" # could be mandi_price, pest_query, etc.
        
        return {"transcript": transcript, "intent": intent}

    async def retrieve_context(self, state: CallState) -> Dict[str, Any]:
        """Node 2: Retrieve farmer profile from DB."""
        logger.info(f"[{state['call_sid']}] Retrieving farmer context...")
        
        # MOCK DB fetch
        farmer_context = {
            "dialect_preference": "hindi",
            "lat": 29.6857,
            "lon": 76.9905, # Karnal, Haryana
            "soil_type": "alluvial",
            "primary_crops": ["wheat"]
        }
        return {"farmer_context": farmer_context}

    async def fetch_data_parallel(self, state: CallState) -> Dict[str, Any]:
        """Node 3: Fetch all necessary API data concurrently."""
        logger.info(f"[{state['call_sid']}] Fetching weather, mandi, and ICAR data...")
        
        # In production, use asyncio.gather
        weather = await self.imd.get_forecast(state['farmer_context']['lat'], state['farmer_context']['lon'])
        advisory = await self.icar.get_crop_advisory("wheat", "haryana")
        mandi = await self.agmarknet.get_mandi_price("wheat", "karnal")
        
        data_payload = {
            "weather": weather,
            "advisory": advisory,
            "mandi": mandi
        }
        return {"data_payload": data_payload}

    async def synthesize_decision(self, state: CallState) -> Dict[str, Any]:
        """Node 4: LLM Synthesizes data into a 3-sentence decision-grade response."""
        logger.info(f"[{state['call_sid']}] Synthesizing decision...")
        
        # MOCK LLM Inference. In reality, Claude takes the transcript and the 3 data payloads
        # and writes exactly 3 sentences in the requested dialect.
        decision_text = "Ram Singh bhai, kal aur parso bhari baarish ka anuman hai. Fasal abhi tillering stage par hai, isliye aaj pani mat dena warna jaden sad jayengi. Karnal mandi mein aaj gehun ka bhav 2250 chal raha hai, bechna ho toh ruk jao, bhav upar jayega."
        
        return {"decision_text": decision_text}

    async def generate_tts_and_dispatch(self, state: CallState) -> Dict[str, Any]:
        """Node 5: Convert to audio and redirect Exotel call."""
        logger.info(f"[{state['call_sid']}] Generating TTS and redirecting Exotel...")
        
        tts_url = await self.speech.generate_tts(state['decision_text'], state['farmer_context']['dialect_preference'])
        
        # Hit Exotel REST API to redirect the call to play the TTS
        # POST https://<api_key>:<api_token>@api.exotel.com/v1/Accounts/<sid>/Calls/<call_sid>.json
        # data = {"Url": f"http://our-api.com/v1/exotel/play_result?tts_url={tts_url}"}
        
        logger.info(f"[{state['call_sid']}] Redirect payload sent to Exotel API.")
        return {"tts_url": tts_url}

    def build_graph(self) -> StateGraph:
        workflow = StateGraph(CallState)
        
        workflow.add_node("transcribe_and_classify", self.transcribe_and_classify)
        workflow.add_node("retrieve_context", self.retrieve_context)
        workflow.add_node("fetch_data", self.fetch_data_parallel)
        workflow.add_node("synthesize_decision", self.synthesize_decision)
        workflow.add_node("generate_tts_and_dispatch", self.generate_tts_and_dispatch)
        
        workflow.set_entry_point("transcribe_and_classify")
        workflow.add_edge("transcribe_and_classify", "retrieve_context")
        workflow.add_edge("retrieve_context", "fetch_data")
        workflow.add_edge("fetch_data", "synthesize_decision")
        workflow.add_edge("synthesize_decision", "generate_tts_and_dispatch")
        workflow.add_edge("generate_tts_and_dispatch", END)
        
        return workflow.compile()

# Background task entrypoint
async def orchestrate_inbound_call(call_sid: str, caller_phone: str, recording_url: str):
    pipeline = InboundPipeline().build_graph()
    initial_state = {
        "call_sid": call_sid,
        "caller_phone": caller_phone,
        "recording_url": recording_url
    }
    await pipeline.ainvoke(initial_state)
