"""
ICAR Pest & Disease Intelligence Client.
Combines seasonal risk calendars with LLM-driven symptom matching.
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from loguru import logger
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from echoroom.core.config import get_settings

class PestRisk(BaseModel):
    pest: str
    risk: str
    symptom: str

class PestAdvisory(BaseModel):
    risk_level: str
    pests_to_watch: List[str]
    prevention_or_treatment: str

class PestMatch(BaseModel):
    likely_pest: str
    confidence: float
    recommended_action: str

# Pest calendar: crop x month x region -> risk level + specific pests
PEST_CALENDAR = {
    ("WHEAT", "DEC", "NORTH_INDIA"): [
        PestRisk(pest="Aphid", risk="low", symptom="Yellow sticky clusters on leaves"),
        PestRisk(pest="Loose Smut", risk="medium", symptom="Black powder replacing grain")
    ],
    ("WHEAT", "JAN", "NORTH_INDIA"): [
        PestRisk(pest="Aphid", risk="high", symptom="Dense colonies on upper leaves"),
        PestRisk(pest="Yellow Rust", risk="medium", symptom="Yellow stripes on leaves after dew")
    ],
    ("RICE", "AUG", "SOUTH_INDIA"): [
        PestRisk(pest="Stem Borer", risk="high", symptom="Dead heart in young plants")
    ]
}

class PestAdvisoryClient:
    def __init__(self):
        # We use Groq (llama-3.3-70b) for fast classification during the live call.
        self.groq_api_key = get_settings().groq_api_key
        # self.llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=self.groq_api_key, temperature=0.1)

    def get_current_pest_risks(
        self,
        crop: str,
        month: str,
        region: str,
        reported_symptoms: Optional[str] = None
    ) -> PestAdvisory:
        """
        Combine: seasonal risk calendar + farmer's reported symptoms.
        """
        key = (crop.upper(), month.upper(), region.upper())
        risks = PEST_CALENDAR.get(key, [])
        
        watch_list = [r.pest for r in risks if r.risk in ["medium", "high"]]
        
        return PestAdvisory(
            risk_level="high" if watch_list else "low",
            pests_to_watch=watch_list,
            prevention_or_treatment="Spray Propiconazole at 0.1% if yellow rust stripes appear." if "Yellow Rust" in watch_list else "Maintain field sanitation."
        )

    async def match_symptom_to_pest(
        self,
        symptom_description: str,
        crop: str,
        season: str
    ) -> PestMatch:
        """
        Use fast LLM to match description to likely pest.
        """
        logger.info(f"Matching symptom for {crop}: '{symptom_description}'")
        
        # MOCK IMPLEMENTATION (In prod, this is a ChatGroq chain call returning JSON structure)
        return PestMatch(
            likely_pest="Yellow Rust",
            confidence=0.85,
            recommended_action="Apply Propiconazole 25 EC @ 500ml/ha"
        )
