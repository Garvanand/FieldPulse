"""
Profile Enricher.
Builds the farmer's profile incrementally from their call history.
"""
from typing import Optional, List
from pydantic import BaseModel
from loguru import logger
from datetime import date

class CropStage(BaseModel):
    days_from_sowing: tuple[int, int]
    stage: str

class ProfileUpdate(BaseModel):
    detected_crop: Optional[str] = None
    detected_location: Optional[str] = None
    inferred_sowing_date: Optional[date] = None
    current_stage: Optional[str] = None

# Crop Stage Inference mapping
CROP_STAGE_CALENDAR = {
    "WHEAT": [
        CropStage(days_from_sowing=(0, 7), stage="germination"),
        CropStage(days_from_sowing=(8, 25), stage="seedling"),
        CropStage(days_from_sowing=(26, 45), stage="tillering"),
        CropStage(days_from_sowing=(46, 65), stage="jointing"),
        CropStage(days_from_sowing=(66, 90), stage="heading"),
        CropStage(days_from_sowing=(91, 120), stage="grain_filling"),
        CropStage(days_from_sowing=(121, 150), stage="maturity"),
    ],
    "RICE": [
        CropStage(days_from_sowing=(0, 20), stage="nursery"),
        CropStage(days_from_sowing=(21, 50), stage="tillering"),
        CropStage(days_from_sowing=(51, 80), stage="panicle_initiation"),
        CropStage(days_from_sowing=(81, 110), stage="flowering"),
        CropStage(days_from_sowing=(111, 140), stage="maturity"),
    ]
}

class ProfileEnricher:
    async def enrich_from_call(
        self,
        farmer_id: str,
        call_transcript: str,
        call_intent: str,
        call_outcome: str
    ) -> ProfileUpdate:
        """
        Extract agricultural metadata from the raw transcript.
        Runs asynchronously after every call.
        """
        logger.info(f"Enriching profile for {farmer_id} based on latest transcript.")
        
        # MOCK IMPLEMENTATION (Groq LLaMA-3.3-70b extraction)
        # e.g., Transcript: "Mera gehun pichle hafte boya tha, baarish aayegi kya?"
        # Groq extracts: crop=wheat, stage=germination (based on 'pichle hafte')
        
        # Simulating extraction
        update = ProfileUpdate()
        
        if "gehun" in call_transcript.lower() or "wheat" in call_transcript.lower():
            update.detected_crop = "wheat"
            
        if "pichle hafte" in call_transcript.lower() or "last week" in call_transcript.lower():
            # Inferred 7 days ago
            # In reality, calculate from current date
            update.current_stage = "germination" 
            
        return update
