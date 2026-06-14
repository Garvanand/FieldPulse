"""
NBSS&LUP Soil Database Mapping.
Static lookup for district-level soil properties.
"""
from typing import Optional
from pydantic import BaseModel
from loguru import logger

class SoilProperties(BaseModel):
    water_retention: str
    drainage: str
    irrigation_frequency_wheat: str
    flood_risk: str
    drought_tolerance: str

DISTRICT_SOIL_MAP = {
    "Maharashtra": {
        "Nagpur": "black_cotton",
        "Nashik": "red_laterite",
        "Pune": "black_cotton",
    },
    "Punjab": {
        "Ludhiana": "sandy_loam",
        "Amritsar": "loam",
    },
    "Haryana": {
        "Karnal": "alluvial",
        "Kurukshetra": "alluvial"
    }
}

SOIL_PROPERTIES = {
    "black_cotton": SoilProperties(
        water_retention="high",
        drainage="poor",
        irrigation_frequency_wheat="every_10_days",
        flood_risk="high",
        drought_tolerance="medium"
    ),
    "sandy_loam": SoilProperties(
        water_retention="low",
        drainage="excellent",
        irrigation_frequency_wheat="every_6_days",
        flood_risk="low",
        drought_tolerance="low"
    ),
    "alluvial": SoilProperties(
        water_retention="medium",
        drainage="good",
        irrigation_frequency_wheat="every_8_days",
        flood_risk="medium",
        drought_tolerance="medium"
    ),
    "loam": SoilProperties(
        water_retention="medium",
        drainage="good",
        irrigation_frequency_wheat="every_7_days",
        flood_risk="medium",
        drought_tolerance="high"
    ),
    "red_laterite": SoilProperties(
        water_retention="low",
        drainage="excellent",
        irrigation_frequency_wheat="every_5_days",
        flood_risk="low",
        drought_tolerance="poor"
    )
}

class SoilClient:
    def get_soil_properties(self, state: str, district: str) -> Optional[SoilProperties]:
        """
        Retrieves the standard soil properties for a given district.
        """
        logger.info(f"Looking up soil properties for {district}, {state}")
        
        soil_type = DISTRICT_SOIL_MAP.get(state, {}).get(district)
        if not soil_type:
            # Fallback for north-west plains
            if state in ["Punjab", "Haryana", "UP"]:
                soil_type = "alluvial"
            else:
                return None
                
        return SOIL_PROPERTIES.get(soil_type)
