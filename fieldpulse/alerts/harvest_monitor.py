"""
Harvest Window Alert Monitor.
Synthesizes crop stage, weather, and mandi prices to determine optimal harvest timing.
"""
from loguru import logger
from datetime import datetime, timedelta

from fieldpulse.profiles.schemas import FarmerProfile
from fieldpulse.data.weather_client import WeatherClient
from fieldpulse.data.mandi_client import MandiPriceClient
from fieldpulse.alerts.queue import AlertQueue, Alert

class HarvestWindowMonitor:
    def __init__(self):
        self.weather_client = WeatherClient()
        self.mandi_client = MandiPriceClient()
        self.queue = AlertQueue()

    async def check_harvest_windows(self):
        """
        Celery Beat task — runs daily at 7 AM IST.
        For each farmer with a crop near maturity:
        1. Compute days to harvest
        2. If within window: check weather and prices
        3. Synthesize advice and queue call
        """
        logger.info("Running Harvest Window Monitor...")
        
        # MOCK IMPLEMENTATION
        # In reality, query Postgres for all farmers where expected_harvest is within next 10 days
        
        # Assume farmer is 3 days out from wheat harvest
        crop = "wheat"
        lat, lon = 29.68, 76.99
        
        # 1. Check weather (will rain delay harvest?)
        forecast = await self.weather_client.get_3day_forecast(lat, lon)
        rain_risk = forecast.daily_precipitation_prob[0] > 30 or forecast.daily_precipitation_prob[1] > 30
        
        # 2. Check prices (is today a good day to sell?)
        prices = await self.mandi_client.get_mandi_prices(crop, "Haryana")
        good_price = prices[0].modal_price > 2200 if prices else False
        
        # 3. Synthesize
        if rain_risk:
            advice = "Kisan bhai, aane wale dino mein barish ka anumaan hai. Fasal jaldi kaat lein."
        elif good_price:
            advice = f"Kisan bhai, mandi mein gehun ka rate badhiya chal raha hai ({prices[0].modal_price}). Fasal kaatne ka sahi waqt hai."
        else:
            advice = "Mausam saaf hai. Aap apne hisab se fasal kaat sakte hain."
            
        logger.info(f"Generated Harvest Advice: {advice}")
        
        # 4. Queue proactive call
        alert = Alert("alert_harvest", "harvest_window", {"advice": advice, "crop": crop})
        await self.queue.queue_alert("f1", alert)
