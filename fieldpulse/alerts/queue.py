"""
Alert Queue Management.
Prevents alert fatigue by rate-limiting outbound calls per farmer per day.
"""
from typing import Dict, Any
from loguru import logger
from datetime import datetime

class Alert:
    def __init__(self, alert_id: str, alert_type: str, context: Dict[str, Any]):
        self.alert_id = alert_id
        self.alert_type = alert_type
        self.context = context

class AlertQueue:
    MAX_ALERTS_PER_DAY = 2          # max outbound calls per farmer per day
    PRIORITY_ORDER = [
        "outbreak_alert",           # highest priority
        "frost_warning",
        "heavy_rain_warning",
        "price_threshold",
        "harvest_window",
        "weekly_summary"            # lowest priority
    ]

    async def queue_alert(self, farmer_id: str, alert: Alert) -> bool:
        """
        Check: has this farmer already received MAX_ALERTS_PER_DAY today?
        If yes: add to tomorrow's queue (unless critical)
        Critical alerts (outbreak, frost) bypass daily limit.
        """
        logger.info(f"Evaluating alert {alert.alert_type} for farmer {farmer_id}")
        
        # MOCK IMPLEMENTATION
        # In reality, query Redis to get today's call count for farmer_id
        calls_today = 0 # mock
        
        is_critical = alert.alert_type in ["outbreak_alert", "frost_warning"]
        
        if calls_today >= self.MAX_ALERTS_PER_DAY and not is_critical:
            logger.info(f"Farmer {farmer_id} hit daily alert limit. Queueing {alert.alert_type} for tomorrow.")
            # Add to redis deferred queue
            return False
            
        logger.info(f"Queuing {alert.alert_type} for immediate dispatch to {farmer_id}.")
        # Proceed with dispatch
        return True
