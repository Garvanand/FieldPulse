"""
Outbound Call LangGraph Pipeline.
Handles proactive alerts (price thresholds, outbreaks, extreme weather)
by generating a personalized TTS message and dispatching an outbound Exotel call.
"""
from typing import Dict, Any, TypedDict, Literal
import urllib.parse
from loguru import logger
from langgraph.graph import StateGraph, END
import httpx

from echoroom.core.config import get_settings
from fieldpulse.core.speech import SpeechEngine

class OutboundState(TypedDict):
    alert_id: str
    target_phone: str
    alert_type: Literal["price_threshold", "outbreak_warning", "weather_alert"]
    alert_context: Dict[str, Any]
    personalized_message: str
    tts_url: str
    dispatch_status: str

class OutboundPipeline:
    def __init__(self):
        self.speech = SpeechEngine()
        
    async def generate_personalized_message(self, state: OutboundState) -> Dict[str, Any]:
        """Node 1: LLM generates the dialect-specific alert message."""
        logger.info(f"[{state['alert_id']}] Generating message for {state['target_phone']}")
        
        # MOCK LLM Inference based on alert_type
        if state["alert_type"] == "price_threshold":
            msg = f"Kisan bhai, aapka set kiya hua gehun ka bhav aa gaya hai. Karnal mandi mein aaj rate 2300 rupaye chal raha hai."
        elif state["alert_type"] == "outbreak_warning":
            msg = f"Kisan bhai savdhaan! Aapke 15 kilometer ke daayre mein yellow rust bimari fail rahi hai. Apni fasal zarur check karein."
        else:
            msg = "Kisan bhai, kal mausam kharab hone ki sambhavna hai."
            
        return {"personalized_message": msg}

    async def generate_tts(self, state: OutboundState) -> Dict[str, Any]:
        """Node 2: Convert to audio."""
        logger.info(f"[{state['alert_id']}] Generating TTS...")
        tts_url = await self.speech.generate_tts(state['personalized_message'])
        return {"tts_url": tts_url}

    async def dispatch_exotel_call(self, state: OutboundState) -> Dict[str, Any]:
        """Node 3: Hit Exotel API to place outbound call."""
        logger.info(f"[{state['alert_id']}] Dispatching Exotel outbound call to {state['target_phone']}")
        
        # In reality:
        # POST https://<api_key>:<api_token>@api.exotel.com/v1/Accounts/<sid>/Calls/connect.json
        # data = {"From": "080XXXXX", "To": state['target_phone'], "CallerId": "080XXXXX", "Url": state['tts_url']}
        
        return {"dispatch_status": "success"}

    def build_graph(self) -> StateGraph:
        workflow = StateGraph(OutboundState)
        
        workflow.add_node("generate_message", self.generate_personalized_message)
        workflow.add_node("generate_tts", self.generate_tts)
        workflow.add_node("dispatch_exotel", self.dispatch_exotel_call)
        
        workflow.set_entry_point("generate_message")
        workflow.add_edge("generate_message", "generate_tts")
        workflow.add_edge("generate_tts", "dispatch_exotel")
        workflow.add_edge("dispatch_exotel", END)
        
        return workflow.compile()
