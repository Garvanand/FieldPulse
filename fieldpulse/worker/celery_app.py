import os
from celery import Celery

redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/7")

celery_app = Celery(
    "fieldpulse_worker",
    broker=redis_url,
    backend=redis_url,
    include=["fieldpulse.worker.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
)

# Schedule for periodic background scanning
celery_app.conf.beat_schedule = {
    "scan-outbreaks-every-4-hours": {
        "task": "fieldpulse.worker.tasks.check_for_outbreaks",
        "schedule": 14400.0, # 4 hours
    },
    "check-price-thresholds-daily": {
        "task": "fieldpulse.worker.tasks.check_price_thresholds",
        "schedule": 86400.0, # 24 hours
    }
}
