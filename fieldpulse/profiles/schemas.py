"""
Farmer Profile and Voice Macro Schemas.
"""
from typing import Optional, List, Literal
from pydantic import BaseModel
from datetime import datetime, date
from decimal import Decimal

class CropProfile(BaseModel):
    crop_name: str
    crop_normalized: str            # AGMARKNET commodity code
    sowing_date: Optional[date]     # inferred or reported
    expected_harvest: Optional[date]  # inferred from sowing + crop calendar
    current_stage: Optional[str]    # "germination", "tillering", "flowering"
    area_acres: Optional[float]
    irrigation_type: Optional[str]  # "rainfed", "canal", "borewell", "drip"

class PriceThreshold(BaseModel):
    threshold_id: str
    crop: str
    trigger_type: Literal["above", "below"]
    price_per_quintal: Decimal
    is_active: bool
    created_via: Literal["voice", "manual"]
    triggered_count: int
    last_triggered_at: Optional[datetime]

class AlertPreferences(BaseModel):
    receive_price_alerts: bool = True
    receive_outbreak_alerts: bool = True
    receive_weather_alerts: bool = True

class FarmerProfile(BaseModel):
    farmer_id: str
    phone_number: str               # primary identifier
    name: Optional[str]             # self-reported, often not given
    village_name: Optional[str]
    district: str
    state: str
    lat: Optional[float]
    lon: Optional[float]
    dialect: str                    # auto-detected from speech patterns
    language: str                   # "hindi", "marathi", "kannada", etc.
    preferred_call_time: Optional[str]  # "morning", "evening"

    # Agricultural profile
    current_crops: List[CropProfile]
    soil_type: Optional[str]        # from NBSS&LUP lookup by district
    farm_size_acres: Optional[float]  # self-reported

    # Intelligence profile
    price_thresholds: List[PriceThreshold]
    alert_preferences: AlertPreferences
    reliability_score: float        # 0-1, based on report accuracy

    # Usage stats
    call_count: int
    last_call_at: Optional[datetime]
    total_call_minutes: int
    created_at: datetime
