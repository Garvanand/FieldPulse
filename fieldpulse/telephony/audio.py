"""
Audio Processing Pipeline for FieldPulse Telephony.
Handles Exotel MP3 to IndicWhisper WAV conversions.
"""
import io
import uuid
import httpx
from pydub import AudioSegment
from loguru import logger
import os

class CallAudioProcessor:

    async def download_recording(self, recording_url: str) -> bytes:
        """
        Download from Exotel's recording URL.
        Auth: Exotel uses HTTP Basic Auth (SID:Token) if private, otherwise open if public.
        Format: MP3, 8kHz, mono (Exotel default)
        """
        logger.info(f"Downloading Exotel recording from {recording_url}")
        
        # MOCK IMPLEMENTATION OR REAL IF ACCESSIBLE:
        # In a real setup, we might need auth headers
        async with httpx.AsyncClient() as client:
            resp = await client.get(recording_url)
            resp.raise_for_status()
            return resp.content

    async def convert_to_asr_format(self, mp3_bytes: bytes) -> bytes:
        """
        Convert MP3 8kHz -> WAV 16kHz mono (IndicWhisper requirement).
        Latency target: < 500ms for 30s audio.
        Requires ffmpeg installed on the system.
        """
        logger.info("Converting MP3 to 16kHz WAV mono for ASR...")
        
        try:
            audio = AudioSegment.from_file(io.BytesIO(mp3_bytes), format="mp3")
            
            # Convert to mono
            if audio.channels > 1:
                audio = audio.set_channels(1)
            
            # Convert to 16kHz
            if audio.frame_rate != 16000:
                audio = audio.set_frame_rate(16000)
                
            wav_io = io.BytesIO()
            audio.export(wav_io, format="wav")
            return wav_io.getvalue()
        except Exception as e:
            logger.error(f"Audio conversion failed: {e}")
            raise

    async def upload_response_audio(self, wav_bytes: bytes) -> str:
        """
        Upload generated TTS audio to accessible URL for Exotel to play.
        For MVP, we simulate uploading to S3 or a local FastAPI public dir.
        Returns: publicly accessible URL (Exotel must be able to reach it)
        """
        logger.info("Uploading TTS audio to public bucket...")
        
        # MOCK S3 UPLOAD
        filename = f"response_{uuid.uuid4().hex[:8]}.wav"
        public_url = f"https://fieldpulse-assets.s3.ap-south-1.amazonaws.com/responses/{filename}"
        
        return public_url
