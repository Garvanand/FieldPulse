# FieldPulse Architecture (AgentOS Day 08/09/10)

## Overview
FieldPulse is the voice-native agricultural intelligence module designed to deliver decision-grade intelligence to Indian smallholder farmers via toll-free basic phone connections.

## Core Mechanisms
1. **Decision-Grade Intelligence Engine**: Fuses multiple APIs (weather, prices, soil, pests) into a single 3-sentence recommendation in the farmer's dialect using Claude 3 Opus.
2. **Peer Calibration Network**: Uses a TimescaleDB hypertable + DBSCAN algorithm to spatially cluster farmer symptom reports and detect agricultural outbreaks before they spread.
3. **Proactive Alerting**: Celery Beat schedules outbound calls via Exotel to warn farmers of impending frost, localized pest outbreaks, or optimal harvest windows.
4. **Voice-Configured Macros**: Enables farmers to set market price trigger alerts using natural dialect speech.

## Component Layout

### `/api/` & `/telephony/`
Manages the strict Exotel SLA requirements. `webhook_handler.py` rapidly returns ExoML holding tracks while routing actual transcript logic to background Celery workers. `outbound.py` manages the Exotel rate limit queues (10 calls/minute max).

### `/data/`
- `weather_client.py`: IMD / Open-Meteo
- `mandi_client.py`: AGMARKNET prices
- `pest_client.py`: ICAR pest calendars + LLM matching
- `soil_client.py`: NBSS&LUP static mapping

### `/intelligence/`
- `decision_engine.py`: The Claude-powered synthesizer ensuring 3-sentence compliance (Action, Reason, Contingency).
- `outbreak_detector.py`: Scans TimescaleDB using Haversine-based DBSCAN clustering.

### `/alerts/`
- `queue.py`: Manages outbound rate-limiting (max 2 alerts per day per farmer).
- `weather_monitor.py` / `price_monitor.py` / `harvest_monitor.py`: The Celery Beat tasks performing proactive intelligence scans.

### `/voice/`
- `asr_client.py`: Transcription wrapper boosted with agricultural domain hotwords.
- `tts_client.py`: AI4Bharat IndicTTS wrapper mapped dynamically to dialects.

## Deployment Topology
Runs within the AgentOS Docker network:
- **FastAPI Server**: Handles Exotel webhooks.
- **Celery Worker**: Executes the heavy LLM inference pipelines.
- **Celery Beat**: Triggers the proactive scans.
- **TimescaleDB (PG15)**: Dedicated time-series database isolated from the main AgentOS Postgres instance to handle high-frequency farmer observations.
