"""
Price Threshold Monitor.
Executes periodic scans against AGMARKNET to trigger voice-configured macros.
"""
from loguru import logger
from datetime import datetime
from typing import List

from fieldpulse.profiles.schemas import FarmerProfile, PriceThreshold
from fieldpulse.data.mandi_client import MandiPrice, MandiPriceClient
from fieldpulse.alerts.queue import AlertQueue, Alert

class PriceThresholdMonitor:
    def __init__(self):
        self.mandi_client = MandiPriceClient()
        self.queue = AlertQueue()

    async def check_all_thresholds(self):
        """
        Celery Beat task — runs every 30 minutes during market hours.
        """
        logger.info("Starting Price Threshold Scan...")
        
        # 1. Load all active PriceThreshold records from PostgreSQL
        # MOCK DB LOAD
        thresholds = [
            PriceThreshold(
                threshold_id="thr_123", crop="wheat", trigger_type="above",
                price_per_quintal=2200, is_active=True, created_via="voice",
                triggered_count=0, last_triggered_at=None
            )
        ]
        
        # 2. Group by crop (minimize API calls)
        crops_to_check = set(t.crop for t in thresholds)
        
        for crop in crops_to_check:
            # 3. Fetch latest mandi prices
            # We mock the state/district here for brevity
            prices = await self.mandi_client.get_mandi_prices(crop, "Haryana", "Karnal")
            if not prices:
                continue
                
            modal_price = prices[0].modal_price
            
            # 4. For each threshold: compare current price to threshold
            for t in [x for x in thresholds if x.crop == crop]:
                triggered = False
                if t.trigger_type == "above" and modal_price >= t.price_per_quintal:
                    triggered = True
                elif t.trigger_type == "below" and modal_price <= t.price_per_quintal:
                    triggered = True
                    
                if triggered:
                    logger.info(f"Threshold {t.threshold_id} triggered! {modal_price} {t.trigger_type} {t.price_per_quintal}")
                    
                    # 5. If triggered: queue outbound call to farmer
                    # MOCK Farmer
                    farmer = FarmerProfile(
                        farmer_id="f1", phone_number="08011112222", district="Karnal", state="Haryana",
                        dialect="hindi", language="hindi", current_crops=[], price_thresholds=[],
                        alert_preferences=None, reliability_score=1.0, call_count=1, total_call_minutes=1, created_at=datetime.utcnow()
                    )
                    
                    alert = Alert("alert_price", "price_threshold", {"crop": crop, "price": modal_price})
                    await self.queue.queue_alert(farmer.farmer_id, alert)
                    
                    # 6. Update: last_triggered_at, triggered_count
                    # 7. Deactivate threshold if: farmer requested one-time alert

    async def generate_price_alert_audio(
        self,
        farmer: FarmerProfile,
        threshold: PriceThreshold,
        current_prices: List[MandiPrice]
    ) -> str:
        """
        Generate alert audio in farmer's dialect.
        """
        price = current_prices[0]
        direction = "upar" if threshold.trigger_type == "above" else "neeche"
        
        # This string gets sent to IndicTTS
        message = f"Kisan bhai, FieldPulse yahan se. {threshold.crop} ka bhav aaj {price.mandi_name} mein {price.modal_price} rupaye quintal hai, jo aapke {threshold.price_per_quintal} rupaye ke target se {direction} gaya hai. Abhi bechne ka sahi waqt lag raha hai. Mandi ke baare mein aur jaankari ke liye hash dabaiye."
        
        logger.info(f"Generated TTS Message: {message}")
        
        # MOCK uploading to S3
        return f"https://fieldpulse-assets.s3.ap-south-1.amazonaws.com/alerts/price_{threshold.threshold_id}.wav"
