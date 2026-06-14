"""
Voice-Configured Macros.
Allows farmers to set automated thresholds simply by speaking.
"""
from typing import Optional
from loguru import logger
from decimal import Decimal
import uuid
import httpx

from fieldpulse.profiles.schemas import FarmerProfile, PriceThreshold
from echoroom.core.config import get_settings

class VoiceMacroExtractor:
    def __init__(self):
        self.groq_key = get_settings().groq_api_key

    async def extract_price_threshold(
        self,
        voice_transcript: str,
        farmer_profile: FarmerProfile
    ) -> Optional[PriceThreshold]:
        """
        Use fast LLM path to extract threshold intents from voice.
        Returns None if it's just a normal query.
        """
        logger.info(f"Extracting voice macros from: '{voice_transcript}'")
        
        # MOCK IMPLEMENTATION of LLM extraction.
        # In reality, passes transcript to Llama-3.3-70b via Groq.
        # Prompt: "Does this transcript contain a request to be notified when a crop price crosses a threshold?"
        
        # Simulating detection of "Jab gehu ka bhav 2200 rupaye se upar jaaye, mujhe phone karo"
        if "bhav" in voice_transcript.lower() and "upar" in voice_transcript.lower() and "2200" in voice_transcript:
            logger.info("Voice Macro Detected: Price Threshold Set")
            return PriceThreshold(
                threshold_id=f"thr_{uuid.uuid4().hex[:8]}",
                crop="wheat",
                trigger_type="above",
                price_per_quintal=Decimal("2200.00"),
                is_active=True,
                created_via="voice",
                triggered_count=0,
                last_triggered_at=None
            )
            
        return None

    async def confirm_threshold_with_farmer(
        self,
        threshold: PriceThreshold,
        call_sid: str
    ):
        """
        Plays confirmation back to the farmer using Exotel REST API.
        """
        direction = "upar" if threshold.trigger_type == "above" else "neeche"
        
        # This will be passed to IndicTTS in reality
        confirmation_text = f"Maine samjha — jab {threshold.crop} ka bhav {direction} {threshold.price_per_quintal} rupaye ho, aapko phone karunga. Sahi hai? Haan ke liye 1 dabaiye."
        
        logger.info(f"Confirming macro over call {call_sid}: {confirmation_text}")
        
        # Mocking the generation and dispatch to Exotel's Gather/Play ExoML
        mock_audio_url = "https://fieldpulse-assets.s3.ap-south-1.amazonaws.com/tts/macro_confirm_123.wav"
        
        # Exotel REST dispatch logic would execute here using ExoMLRedirect or Exotel Call Say
        pass
