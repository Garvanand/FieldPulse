"""
PostgreSQL Models for FieldPulse.
Stores static/slow-moving farmer profile data and price thresholds.
"""
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class FarmerProfile(Base):
    __tablename__ = "fieldpulse_farmer_profiles"
    
    phone_number = Column(String, primary_key=True, index=True)
    dialect_preference = Column(String, default="hindi") # e.g., hindi, bhojpuri, haryanvi
    home_location_lat = Column(Float, nullable=True)
    home_location_lon = Column(Float, nullable=True)
    home_district = Column(String, nullable=True)
    soil_type = Column(String, nullable=True) # e.g., black_cotton, alluvial
    primary_crops = Column(JSON, default=list) # e.g., ["wheat", "mustard"]
    created_at = Column(DateTime, default=datetime.utcnow)
    last_called_at = Column(DateTime, nullable=True)

class PriceThreshold(Base):
    __tablename__ = "fieldpulse_price_thresholds"
    
    threshold_id = Column(String, primary_key=True)
    phone_number = Column(String, ForeignKey("fieldpulse_farmer_profiles.phone_number"))
    crop = Column(String, index=True)
    target_price = Column(Float)
    mandi_name = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
