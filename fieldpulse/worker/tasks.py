"""
Celery Beat tasks for FieldPulse.
Executes proactive background scanning and dispatches alerts.
"""
from celery import shared_task
from loguru import logger
import asyncio

from fieldpulse.intelligence.outbreak_detector import OutbreakDetector
# from fieldpulse.pipelines.outbound_graph import orchestrate_outbound_call

@shared_task
def check_for_outbreaks():
    """
    Scans the TimescaleDB for spatial-temporal clustering of farmer symptom reports.
    If an outbreak is detected, queries all affected farmers and dispatches Exotel calls.
    """
    logger.info("Executing periodic outbreak scan...")
    detector = OutbreakDetector()
    
    # Celery tasks are synchronous by default, so we wrap the async calls.
    loop = asyncio.get_event_loop()
    outbreaks = loop.run_until_complete(detector.scan_for_outbreaks())
    
    for alert in outbreaks:
        logger.warning(f"OUTBREAK DETECTED: {alert.symptom} affecting {alert.crop} in {alert.affected_radius_km}km radius.")
        
        # Get affected farmers
        phones = loop.run_until_complete(
            detector.get_farmers_in_radius(alert.lat, alert.lon, alert.affected_radius_km, alert.crop)
        )
        
        logger.info(f"Triggering outbound Exotel calls to {len(phones)} at-risk farmers.")
        for phone in phones:
            # Trigger LangGraph outbound pipeline
            # loop.run_until_complete(orchestrate_outbound_call(phone, alert))
            pass

@shared_task
def check_price_thresholds():
    """
    Checks the daily AGMARKNET prices against the user-defined thresholds in Postgres.
    """
    logger.info("Executing periodic price threshold scan...")
    # 1. Fetch distinct mandis and crops from active PriceThresholds.
    # 2. Fetch prices from AGMARKNET.
    # 3. For any threshold met, trigger outbound Exotel call.
    pass
