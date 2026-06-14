"""
TimescaleDB Models for FieldPulse.
Hypertable definitions for high-frequency, time-series farmer observations
to enable spatiotemporal clustering for outbreak detection.
"""
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class FarmerObservation(Base):
    __tablename__ = "fieldpulse_farmer_observations"
    
    # In TimescaleDB, we partition this table by 'time'.
    # A standard setup script will execute: 
    # SELECT create_hypertable('fieldpulse_farmer_observations', 'time');
    
    observation_id = Column(String, primary_key=True)
    time = Column(DateTime, default=datetime.utcnow, primary_key=True, index=True) # Must be part of PK for hypertables sometimes, depending on setup
    phone_number = Column(String, index=True)
    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)
    crop = Column(String, index=True)
    symptom_category = Column(String, index=True) # e.g., "yellowing_leaves", "pest_sighting", "drought_stress"
    raw_transcript = Column(String)               # What the farmer actually said
    
    # We will use PostGIS or Earthdistance for radius queries:
    # WHERE earth_box(ll_to_earth(lat, lon), radius) @> ll_to_earth(obs.lat, obs.lon)
