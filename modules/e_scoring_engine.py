"""Module E: Scoring Engine - Rank results by relevance"""
import math
import yaml
import os
from models.business import Business
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

with open('config/settings.yaml') as f:
    config = yaml.safe_load(f)

llm = ChatGroq(
    groq_api_key=os.getenv('GROQ_API_KEY'),
    model=config['groq']['model'],
    temperature=0.1
)

RANKING_PROMPT = PromptTemplate(
    input_variables=["query", "businesses"],
    template="""You are an expert local guide. Given a user query and found places, assign a relevance score 1-10 for each.

User Query: {query}
Found Places:
{businesses}

Return ONLY a JSON dict where key is the exact Place Name and value is integer score (1-10). NO OTHER TEXT.
Example: {{"Dhaka University": 10, "BUET DSW Building": 2}}"""
)

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance in km between two points"""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def calculate_score(business: Business, user_lat: float, user_lon: float, semantic_multiplier: float = 1.0) -> float:
    """Calculate composite score for a business"""
    rating_weight = config['scoring']['rating_weight']
    relevance_weight = config['scoring']['relevance_weight']
    distance_weight = config['scoring']['distance_weight']

    rating_score = business.rating / 5.0 if business.rating else 0

    distance = haversine_distance(user_lat, user_lon, business.latitude, business.longitude)
    max_distance = 10.0
    distance_score = max(0, 1 - (distance / max_distance))

    relevance_score = min(1, (business.rating_count or 0) / 100)

    base_score = (rating_score * rating_weight) + (relevance_score * relevance_weight) + (distance_score * distance_weight)
    final_score = base_score * semantic_multiplier

    return round(final_score, 3)

def rank_businesses(businesses: list[Business], user_lat: float, user_lon: float, original_query: str = "") -> list[Business]:
    """Rank businesses by composite score with AI evaluation"""
    if not businesses:
        return []

    semantic_scores = {}
    try:
        if original_query:
            business_names = "\n".join([f"- {b.name}" for b in businesses if b.name])
            chain = RANKING_PROMPT | llm
            response = chain.invoke({"query": original_query, "businesses": business_names})
            import json
            text = response.content.strip()
            if text.startswith("```json"): text = text[7:]
            if text.startswith("```"): text = text[3:]
            if text.endswith("```"): text = text[:-3]
            semantic_scores = json.loads(text.strip())
    except Exception as e:
        print(f"Skipping LLM scoring: {e}")

    scored = []
    for b in businesses:
        ai_score_raw = semantic_scores.get(b.name, 5)
        ai_multiplier = max(0.1, ai_score_raw / 10.0)
        final_score = calculate_score(b, user_lat, user_lon, semantic_multiplier=ai_multiplier)
        distance = haversine_distance(user_lat, user_lon, b.latitude, b.longitude)
        b.distance_km = round(distance, 2)
        b.score = final_score
        scored.append((b, final_score))

    scored.sort(key=lambda x: x[1], reverse=True)
    return [b for b, _ in scored]
