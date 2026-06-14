"""
AGMARKNET Mandi Price Client.
Fetches daily wholesale prices and normalizes commodity names.
"""
from typing import Optional, List
from pydantic import BaseModel
from loguru import logger
import math

class MandiPrice(BaseModel):
    mandi_name: str
    min_price: float
    max_price: float
    modal_price: float
    date: str
    distance_km: Optional[float] = None

class MandiPriceClient:
    COMMODITY_MAP = {
        "wheat": "WHEAT", "gehu": "WHEAT", "गेहूं": "WHEAT",
        "rice": "PADDY", "chawal": "PADDY", "dhan": "PADDY",
        "cotton": "COTTON", "kapas": "COTTON",
        "soybean": "SOYABEAN", "soya": "SOYABEAN",
        "onion": "ONION", "pyaz": "ONION", "kanda": "ONION",
        "tomato": "TOMATO", "tamatar": "TOMATO",
        "potato": "POTATO", "aloo": "POTATO",
        "sugarcane": "SUGARCANE", "ganna": "SUGARCANE",
        "maize": "MAIZE", "makka": "MAIZE",
        "mustard": "RAPESEED", "sarson": "RAPESEED",
        "chana": "GRAM", "chickpea": "GRAM",
        "moong": "MOONG", "urad": "BLACKGRAM"
    }

    async def get_mandi_prices(
        self,
        commodity: str,
        state: str,
        district: Optional[str] = None
    ) -> List[MandiPrice]:
        """
        Retrieves today's prices from nearest mandis.
        """
        normalized_commodity = self.COMMODITY_MAP.get(commodity.lower(), commodity.upper())
        logger.info(f"Fetching AGMARKNET prices for {normalized_commodity} in {state}/{district}")
        
        # MOCK IMPLEMENTATION (In production, hits redis cache or data.gov.in)
        return [
            MandiPrice(
                mandi_name=f"{district} Central Mandi" if district else "State Central Mandi",
                min_price=2200.0,
                max_price=2350.0,
                modal_price=2250.0,
                date="2026-06-14",
                distance_km=14.5
            )
        ]

    def find_nearest_mandis(
        self,
        village_lat: float,
        village_lon: float,
        state: str,
        top_k: int = 3
    ) -> List[str]:
        """
        Return nearest mandi names by straight-line distance.
        """
        # Static mock data
        return ["Karnal Central", "Panipat Galla Mandi", "Kurukshetra Market"]
