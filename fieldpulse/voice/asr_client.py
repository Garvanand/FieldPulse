"""
Agricultural ASR Client.
Extends base transcription with dialect-specific vocabulary boosting.
"""
from loguru import logger
from typing import List, Dict
from pydantic import BaseModel

class TranscriptionResult(BaseModel):
    text: str
    language: str
    confidence: float

AGRICULTURAL_VOCABULARY_BOOST = {
    # Crop names in multiple scripts/languages
    "crop_terms": [
        "gehu", "gahu", "dhan", "chawal", "makka", "jowar", "bajra",
        "cotton", "kapas", "soya", "sarson", "chana", "moong", "urad",
        "tamatar", "pyaz", "aloo", "mirchi", "bhindi", "brinjal"
    ],
    # Pest names
    "pest_terms": [
        "aphid", "mahu", "thrips", "stemfly", "bollworm", "rust",
        "blast", "blight", "wilt", "mosaic", "smut", "tikka"
    ],
    # Agricultural actions
    "action_terms": [
        "sinchai", "dawai", "spray", "kataai", "bawaai", "khad",
        "urea", "dap", "potash", "herbicide", "pesticide", "fungicide"
    ]
}

class AgriculturalASRClient:
    async def transcribe_farm_call(
        self,
        audio_bytes: bytes,
        farmer_language: str,
        vocabulary_hints: List[str] = []
    ) -> TranscriptionResult:
        """
        Primary: AI4Bharat Dhruva ASR.
        Fallback: GroqCloud Whisper large-v3.
        """
        logger.info(f"Transcribing audio with {farmer_language} dialect and agricultural boosting.")
        
        # MOCK IMPLEMENTATION
        # In reality, passes vocabulary_hints to AI4Bharat hotwords parameter
        all_hints = AGRICULTURAL_VOCABULARY_BOOST["crop_terms"] + \
                    AGRICULTURAL_VOCABULARY_BOOST["pest_terms"] + \
                    AGRICULTURAL_VOCABULARY_BOOST["action_terms"] + \
                    vocabulary_hints
                    
        # Simulating a transcribed result
        result = TranscriptionResult(
            text="Jab gehu ka bhav 2200 rupaye se upar jaaye, mujhe phone karo",
            language=farmer_language,
            confidence=0.94
        )
        
        return result
