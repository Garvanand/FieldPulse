"""
IMD and Open-Meteo Weather Client.
Fetches hyper-local forecasting and interprets it into agricultural impact.
"""
import httpx
from typing import Optional, List, Dict
from pydantic import BaseModel
from loguru import logger

class WeatherForecast(BaseModel):
    lat: float
    lon: float
    daily_precipitation_prob: List[int]  # Next 3 days
    daily_max_temp: List[float]
    daily_min_temp: List[float]
    hourly_rain_prob_day1: List[int]
    heat_stress_risk: bool
    frost_risk: bool

class WeatherInterpretation(BaseModel):
    rain_impact: str
    temperature_impact: str
    overall_weather_context: str

class WeatherClient:
    async def get_3day_forecast(
        self,
        lat: float,
        lon: float,
        village_name: Optional[str] = None
    ) -> WeatherForecast:
        """
        Fetches 3-day forecast primarily using Open-Meteo.
        """
        logger.info(f"Fetching Open-Meteo forecast for {lat}, {lon}")
        
        # MOCK IMPLEMENTATION OR API CALL
        # url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=precipitation_probability,temperature_2m,wind_speed_10m&forecast_days=3"
        # async with httpx.AsyncClient() as client:
        #     resp = await client.get(url)
        #     data = resp.json()
        
        return WeatherForecast(
            lat=lat,
            lon=lon,
            daily_precipitation_prob=[10, 60, 80],
            daily_max_temp=[32.5, 30.0, 28.5],
            daily_min_temp=[22.0, 21.5, 20.0],
            hourly_rain_prob_day1=[0]*24,
            heat_stress_risk=False,
            frost_risk=False
        )

    def interpret_for_farmer(
        self,
        forecast: WeatherForecast,
        crop: str,
        crop_stage: str
    ) -> WeatherInterpretation:
        """
        Translates raw weather into plain-language crop-specific implications.
        """
        rain_impact = "No immediate rain risk."
        if forecast.daily_precipitation_prob[1] > 50:
            rain_impact = f"High chance of rain ({forecast.daily_precipitation_prob[1]}%) tomorrow. Delay irrigation."
            
        temp_impact = "Normal temperatures."
        if forecast.frost_risk and crop == "wheat" and crop_stage == "flowering":
            temp_impact = "High frost risk tonight. Apply light irrigation to protect flowers."
            
        return WeatherInterpretation(
            rain_impact=rain_impact,
            temperature_impact=temp_impact,
            overall_weather_context=f"{rain_impact} {temp_impact}"
        )
