"""
Weather Alert Monitor.
Scans hyperlocal IMD/Open-Meteo forecasts for critical agricultural risks.
"""
from loguru import logger
from typing import Dict, Any

from fieldpulse.data.weather_client import WeatherClient
from fieldpulse.profiles.schemas import FarmerProfile
from fieldpulse.alerts.queue import AlertQueue, Alert

class WeatherAlertMonitor:
    CRITICAL_WEATHER_THRESHOLDS = {
        "frost_risk": {
            "condition": "min_temp < 2°C",
            "crops_at_risk": ["wheat", "potato", "tomato"],
            "alert_message": "Pala padne ka khatra hai..."
        },
        "heavy_rain": {
            "condition": "precipitation_probability > 80% AND rainfall > 50mm",
            "crops_at_risk": ["wheat", "cotton", "soybean"],
            "alert_message": "Tez barish ka anumaan hai..."
        },
        "heat_stress": {
            "condition": "max_temp > 40°C",
            "crops_at_risk": ["wheat", "vegetables"],
            "alert_message": "Garmi badh sakti hai..."
        },
        "strong_winds": {
            "condition": "wind_speed > 40 kmph",
            "crops_at_risk": ["standing_crops_flowering_stage"],
            "alert_message": "Tez hawa aa sakti hai..."
        }
    }

    def __init__(self):
        self.weather_client = WeatherClient()
        self.queue = AlertQueue()

    async def scan_weather_alerts(self):
        """
        Celery Beat task — runs every 3 hours.
        For each farmer with active crops:
        1. Get 24h forecast for their location
        2. Check against critical thresholds
        3. Match at-risk crops to threshold crop list
        4. If alert warranted: queue outbound call
        """
        logger.info("Executing Weather Alert Scan...")
        
        # MOCK IMPLEMENTATION
        # In reality, fetch all distinct (lat, lon) pairs from FarmerProfiles to minimize API calls
        
        # Mock Farmer
        farmer_crops = ["wheat"]
        lat, lon = 29.6857, 76.9905
        
        forecast = await self.weather_client.get_3day_forecast(lat, lon)
        
        # Check logic against thresholds
        for risk, rules in self.CRITICAL_WEATHER_THRESHOLDS.items():
            trigger = False
            
            # Simple mock evaluation
            if risk == "heavy_rain" and forecast.daily_precipitation_prob[0] > 80:
                trigger = True
            elif risk == "frost_risk" and forecast.daily_min_temp[0] < 2:
                trigger = True
                
            if trigger:
                # Check if farmer grows an at-risk crop
                for c in farmer_crops:
                    if c in rules["crops_at_risk"]:
                        logger.warning(f"Weather Alert Triggered! {risk} for {c} at {lat}, {lon}")
                        
                        alert = Alert(f"alert_weather_{risk}", risk, {"crop": c})
                        await self.queue.queue_alert("f1", alert)
                        break
