"""
Peer Calibration & Outbreak Detection.
Crowd-sourced agricultural intelligence network.
Groups time-windowed farmer observations by geographic proximity (DBSCAN) and symptom similarity.
"""
from typing import List, Dict, Any, Literal, Optional
from pydantic import BaseModel
from loguru import logger
import uuid
from datetime import datetime, timedelta
import numpy as np
from sklearn.cluster import DBSCAN

# Mock representations for the db models
class FarmerObservation(BaseModel):
    observation_id: str
    observed_at: datetime
    farmer_id: str
    lat: float
    lon: float
    crop: str
    symptom_raw: str
    symptom_normalized: str
    pest_matched: str

class FarmerProfile(BaseModel):
    phone_number: str
    dialect_preference: str
    home_location_lat: float
    home_location_lon: float

class GeographicCluster(BaseModel):
    centroid_lat: float
    centroid_lon: float
    observations: List[FarmerObservation]

class OutbreakAlert(BaseModel):
    alert_id: str
    detected_at: datetime
    crop: str
    pest_or_disease: str
    affected_region: str        # human-readable: "50km radius around Nashik"
    centroid_lat: float
    centroid_lon: float
    report_count: int
    symptom_description: str    # synthesized from all reports
    severity_estimate: str      # "early_stage", "moderate", "severe"
    at_risk_farmer_count: int
    prevention_advice: str      # specific action for at-risk farmers
    outbreak_status: Literal["suspected", "confirmed", "resolved"]
    source_observation_ids: List[str]

class OutbreakDetector:
    OUTBREAK_THRESHOLDS = {
        "radius_km": 50,          # geographic cluster radius
        "time_window_hours": 48,  # how recent observations must be
        "min_reports": 3,         # minimum farmers reporting to trigger alert
        "symptom_similarity": 0.7 # semantic similarity threshold for "same symptom"
    }

    async def scan_for_outbreaks(self) -> List[OutbreakAlert]:
        """
        Celery Beat task — runs every 2 hours.
        1. Query last 48h observations from TimescaleDB
        2. Group by crop + geographic cluster (50km radius)
        3. Within group: cluster observations by symptom similarity
        4. Trigger alert if reports >= 3
        5. Validate with LLM.
        """
        logger.info(f"Scanning for outbreaks over last {self.OUTBREAK_THRESHOLDS['time_window_hours']}h...")
        
        # 1. Query last 48h observations from TimescaleDB (MOCK)
        observations = self._get_recent_observations()
        
        # 2 & 3. Compute Geographic clusters
        alerts = []
        # Group by crop
        crops = set(obs.crop for obs in observations)
        for crop in crops:
            crop_obs = [o for o in observations if o.crop == crop]
            clusters = await self.compute_geographic_clusters(crop_obs, self.OUTBREAK_THRESHOLDS["radius_km"])
            
            for cluster in clusters:
                # In reality, we'd do a semantic similarity clustering here using sentence-transformers
                # MOCK: Assuming all in this cluster share similar normalized symptoms for the MVP logic
                if len(cluster.observations) >= self.OUTBREAK_THRESHOLDS["min_reports"]:
                    
                    # 5. Validate with Claude/Groq (Mocked)
                    logger.info(f"Potential outbreak detected for {crop} near {cluster.centroid_lat}, {cluster.centroid_lon}")
                    confirmed = True
                    
                    if confirmed:
                        alert = OutbreakAlert(
                            alert_id=f"alert_{uuid.uuid4().hex[:8]}",
                            detected_at=datetime.utcnow(),
                            crop=crop,
                            pest_or_disease=cluster.observations[0].pest_matched,
                            affected_region="50km radius around Karnal",
                            centroid_lat=cluster.centroid_lat,
                            centroid_lon=cluster.centroid_lon,
                            report_count=len(cluster.observations),
                            symptom_description=cluster.observations[0].symptom_normalized,
                            severity_estimate="early_stage",
                            at_risk_farmer_count=0, # Calculated later
                            prevention_advice="Spray Propiconazole 25 EC at 500ml/ha.",
                            outbreak_status="confirmed",
                            source_observation_ids=[o.observation_id for o in cluster.observations]
                        )
                        alerts.append(alert)
        return alerts

    async def identify_at_risk_farmers(
        self,
        outbreak: OutbreakAlert
    ) -> List[FarmerProfile]:
        """
        Find farmers who should be warned:
        1. Same crop
        2. Within 75km radius of centroid
        3. Haven't reported symptom
        """
        # MOCK IMPLEMENTATION
        # In PostGIS: WHERE crop = :crop AND earth_distance(ll_to_earth(lat, lon), ll_to_earth(centroid_lat, centroid_lon)) <= 75000
        
        logger.info(f"Identifying at-risk farmers for {outbreak.pest_or_disease} in {outbreak.crop}")
        
        return [
            FarmerProfile(phone_number="08011112222", dialect_preference="hindi", home_location_lat=29.7, home_location_lon=76.9),
            FarmerProfile(phone_number="08033334444", dialect_preference="haryanvi", home_location_lat=29.6, home_location_lon=77.0)
        ]

    async def compute_geographic_clusters(
        self,
        observations: List[FarmerObservation],
        radius_km: float
    ) -> List[GeographicCluster]:
        """
        DBSCAN clustering on (lat, lon) pairs using haversine metric.
        eps = radius_km / 6371 (convert km to radians)
        """
        if not observations:
            return []
            
        coords = np.array([[obs.lat, obs.lon] for obs in observations])
        # Convert coords to radians for haversine
        coords_rad = np.radians(coords)
        
        eps = radius_km / 6371.0
        
        db = DBSCAN(eps=eps, min_samples=self.OUTBREAK_THRESHOLDS["min_reports"], metric='haversine', algorithm='ball_tree')
        labels = db.fit_predict(coords_rad)
        
        clusters = []
        unique_labels = set(labels)
        for label in unique_labels:
            if label == -1:
                # Noise points
                continue
                
            cluster_obs = [observations[i] for i in range(len(labels)) if labels[i] == label]
            
            # Calculate centroid
            centroid_lat = np.mean([obs.lat for obs in cluster_obs])
            centroid_lon = np.mean([obs.lon for obs in cluster_obs])
            
            clusters.append(GeographicCluster(
                centroid_lat=centroid_lat,
                centroid_lon=centroid_lon,
                observations=cluster_obs
            ))
            
        return clusters

    def _get_recent_observations(self) -> List[FarmerObservation]:
        """Mock data retrieval."""
        return [
            FarmerObservation(
                observation_id=uuid.uuid4().hex,
                observed_at=datetime.utcnow(),
                farmer_id="f1",
                lat=29.6857, lon=76.9905,
                crop="wheat",
                symptom_raw="patte peele pad gaye",
                symptom_normalized="yellowing leaves with stripes",
                pest_matched="Yellow Rust"
            ),
            FarmerObservation(
                observation_id=uuid.uuid4().hex,
                observed_at=datetime.utcnow(),
                farmer_id="f2",
                lat=29.6900, lon=77.0000,
                crop="wheat",
                symptom_raw="peeli bimari aagyi",
                symptom_normalized="yellowing leaves with stripes",
                pest_matched="Yellow Rust"
            ),
            FarmerObservation(
                observation_id=uuid.uuid4().hex,
                observed_at=datetime.utcnow(),
                farmer_id="f3",
                lat=29.6800, lon=76.9800,
                crop="wheat",
                symptom_raw="peela roge",
                symptom_normalized="yellowing leaves with stripes",
                pest_matched="Yellow Rust"
            )
        ]

async def generate_outbreak_alert_audio(outbreak: OutbreakAlert, farmer: FarmerProfile) -> str:
    """
    Generate personalized alert audio for each farmer.
    Template (in farmer's dialect):
    "[Farmer name], yahan FieldPulse se baat ho rahi hai. 
     Aapke khet ke 50km ke andar [N] kisanon ne [crop] mein 
     [symptom] ki shikayat ki hai. Yeh [pest name] ke lakshan hain.
     Abhi [specific prevention action] karein. Aur baat karni ho 
     to # dabaiye."
    """
    logger.info(f"Generating TTS alert in {farmer.dialect_preference} for {farmer.phone_number}")
    
    # In reality, pass through IndicTTS and upload to MinIO
    # Return pre-signed URL
    mock_s3_url = f"https://fieldpulse-assets.s3.ap-south-1.amazonaws.com/alerts/outbreak_{outbreak.alert_id}.wav"
    return mock_s3_url
