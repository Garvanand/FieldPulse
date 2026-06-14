# FieldPulse (AgentOS Day 08)

FieldPulse is the voice-native agricultural intelligence module designed to deliver decision-grade intelligence to 12 crore Indian smallholder farmers via a toll-free basic phone connection.

## Architecture Highlights
- **Telephony First**: Integrated with Exotel via webhooks, handling the 15-second SLA constraint through async LangGraph dispatching.
- **Decision-Grade Output**: Fuses AGMARKNET mandi prices, IMD weather forecasts, and ICAR advisory data into a single 3-sentence recommendation via Claude-3-Opus.
- **Peer Calibration**: Uses TimescaleDB to track symptom clustering across spatial grids, triggering Celery Beat proactive outbound calls when outbreaks are detected.

## Getting Started
1. `cp .env.example .env` and fill in credentials.
2. `docker-compose up -d`
3. Expose port `8007` to the public internet (e.g., via ngrok) and configure your Exotel incoming call flow to hit `<ngrok_url>/v1/exotel/webhook/inbound`.

## Exotel Account Setup Notes
- **Exotel free trial**: Offers 500 minutes of talk time.
- **Virtual Number (VN)**: You must rent one from the Exotel dashboard to receive calls.
- **Webhook URL**: Must be HTTPS. Use `ngrok` for local development.
- **SLA Constraint**: ExoML must be returned within 15 seconds, otherwise Exotel drops the call. FieldPulse mitigates this by immediately returning a Holding ExoML while processing the audio asynchronously.
- **Production Setup**: Consider procuring a dedicated toll-free number (e.g., 1800-XXX-XXXX) for farmer accessibility.
