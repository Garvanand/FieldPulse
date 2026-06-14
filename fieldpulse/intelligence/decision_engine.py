"""
Agricultural Decision Engine.
The core brain of FieldPulse. Synthesizes complex multi-variate data into a single,
decision-grade recommendation for the farmer.
"""
from typing import Optional, List, Literal
from pydantic import BaseModel
from loguru import logger
import json

from fieldpulse.data.weather_client import WeatherForecast, WeatherInterpretation
from fieldpulse.data.mandi_client import MandiPrice
from fieldpulse.data.pest_client import PestAdvisory
from fieldpulse.data.soil_client import SoilProperties
from fieldpulse.db.models import FarmerProfile

# We would use Langchain Anthropic here in a full deployment
# from langchain_anthropic import ChatAnthropic
from echoroom.core.config import get_settings

class DecisionRecommendation(BaseModel):
    primary_recommendation: str    # 1 sentence, specific action
    reasoning: str                 # 1 sentence, why
    contingency: str               # 1 sentence, "if X happens, then Y"
    urgency: Literal["do_now", "do_today", "do_this_week", "monitor"]
    confidence: float              # 0-1
    data_gaps: List[str]

class DataContext(BaseModel):
    weather_impact: str
    mandi_data: str
    pest_risk: str
    soil_context: str

class AgriculturalDecisionEngine:
    def __init__(self):
        self.api_key = get_settings().anthropic_api_key
        # self.llm = ChatAnthropic(model="claude-3-opus-20240229", api_key=self.api_key, temperature=0.1)

    def build_synthesis_prompt(
        self,
        query_type: str,
        farmer_profile: FarmerProfile,
        data_context: DataContext,
        dialect: str,
        farmer_observation: Optional[str]
    ) -> str:
        """
        Constructs the highly constrained prompt for Claude to generate the dialect-specific recommendation.
        """
        crop_context = f"Crops: {', '.join(farmer_profile.primary_crops)}" if farmer_profile.primary_crops else "Crop unknown"
        
        prompt = f"""
        You are FieldPulse, an expert agricultural advisor for Indian farmers.
        You must provide a decision-grade recommendation based on the following data.
        
        FARMER CONTEXT:
        - Query Type: {query_type}
        - Farmer said: "{farmer_observation or 'Nothing specific'}"
        - {crop_context}
        - Soil: {data_context.soil_context}
        
        LIVE DATA:
        - Weather Impact: {data_context.weather_impact}
        - Pest Risk: {data_context.pest_risk}
        - Market: {data_context.mandi_data}
        
        CONSTRAINTS:
        1. Output EXACTLY 3 sentences. No more, no less.
        2. Sentence 1: The specific action to take (Primary Recommendation). Never say "Monitor". Tell them what to do.
        3. Sentence 2: The reason WHY, based strictly on the live data provided above.
        4. Sentence 3: The contingency. "If [weather/pest condition changes], then [alternative action]."
        5. Speak in {dialect}. Use simple agricultural terms appropriate for a rural Indian farmer. No technical English jargon.
        
        Return a JSON object exactly matching the `DecisionRecommendation` schema.
        """
        return prompt

    async def synthesize_recommendation(
        self,
        query_type: str,
        farmer_profile: FarmerProfile,
        weather: WeatherForecast,
        mandi_prices: Optional[List[MandiPrice]],
        pest_advisory: PestAdvisory,
        soil_properties: SoilProperties,
        farmer_observation: Optional[str]
    ) -> DecisionRecommendation:
        """
        The core synthesis step executed during the live call pipeline.
        Must execute < 5 seconds.
        """
        logger.info(f"Synthesizing decision for {farmer_profile.phone_number} on {query_type}")
        
        # Build DataContext from raw inputs
        mandi_str = f"{mandi_prices[0].mandi_name} price: {mandi_prices[0].modal_price}/q" if mandi_prices else "No price data"
        soil_str = f"{soil_properties.water_retention} water retention, {soil_properties.drainage} drainage" if soil_properties else "Unknown soil"
        
        context = DataContext(
            weather_impact="60% rain tomorrow.", # Ideally interpreted from weather.daily_precipitation_prob
            mandi_data=mandi_str,
            pest_risk=pest_advisory.prevention_or_treatment,
            soil_context=soil_str
        )
        
        prompt = self.build_synthesis_prompt(
            query_type=query_type,
            farmer_profile=farmer_profile,
            data_context=context,
            dialect=farmer_profile.dialect_preference,
            farmer_observation=farmer_observation
        )
        
        # MOCK LLM INVOCATION (Returns structured JSON)
        # In production:
        # response = await self.llm.ainvoke(prompt)
        # return DecisionRecommendation.parse_raw(response.content)
        
        # Mocking the structured response for "hindi" dialect on an irrigation query
        return DecisionRecommendation(
            primary_recommendation="Aaj khet mein paani mat lagana.",
            reasoning="Mangalwar ko barish aane ki 60 pratishat sambhavna hai, aur paani jyada hone se jad sarne ka khatra hai.",
            contingency="Agar budhwar subah tak barish nahi aati, toh dopahar mein sinchai kar dena.",
            urgency="do_today",
            confidence=0.92,
            data_gaps=[]
        )
