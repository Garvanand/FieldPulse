"""
Response Audio Builder.
Concatenates and manages dynamic audio payloads for Exotel dispatch.
"""
from loguru import logger
import uuid

from fieldpulse.intelligence.decision_engine import DecisionRecommendation
from fieldpulse.profiles.schemas import FarmerProfile
from fieldpulse.voice.tts_client import AgriculturalTTSClient

class ResponseAudioBuilder:
    def __init__(self):
        self.tts_client = AgriculturalTTSClient()

    async def build_response_audio(
        self,
        recommendation: DecisionRecommendation,
        farmer: FarmerProfile,
        query_type: str
    ) -> str:
        """
        Pipeline:
        1. Select appropriate template intro (greeting + "aapke sawaal ke baare mein...")
        2. TTS the recommendation (3 sentences)
        3. Append: "Ek aur sawaal pucha hai? Toh baat karna ho to hash dabao."
        4. Concatenate audio segments
        5. Upload to MinIO -> pre-signed URL (5 min expiry for Exotel)
        """
        logger.info(f"Building dynamic audio response for {farmer.phone_number} on {query_type}")
        
        dialect = farmer.dialect_preference
        
        # In production: fetch cached intros/outros from Redis, then synthesize the dynamic body.
        # body_bytes = await self.tts_client.synthesize_recommendation(
        #     f"{recommendation.primary_recommendation} {recommendation.reasoning} {recommendation.contingency}",
        #     dialect
        # )
        
        # MOCK upload to S3 / MinIO
        s3_key = f"responses/{farmer.farmer_id}_{uuid.uuid4().hex[:8]}.wav"
        public_url = f"https://fieldpulse-assets.s3.ap-south-1.amazonaws.com/{s3_key}"
        
        return public_url
