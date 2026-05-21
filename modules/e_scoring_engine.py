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

# Confidence multipliers based on data source
CONFIDENCE_MAP = {
    'google_maps': 1.0,
    'ai_estimated': 0.7,
    'osm_tag': 0.5,
    'estimated': 0.3,
    'unknown': 0.3,
}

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
    """Calculate composite score with confidence weighting."""
    review_weight = config['scoring']['review_weight']
    rating_weight = config['scoring']['rating_weight']
    relevance_weight = config['scoring']['relevance_weight']
    distance_weight = config['scoring']['distance_weight']

    # Rating score (0-5 -> 0-1)
    rating_score = (business.rating or 0) / 5.0

    # Review count score (normalized to 0-1, capped at 5000 reviews)
    review_score = min(1.0, (business.rating_count or 0) / 5000.0)

    # Distance score (closer = higher)
    distance = haversine_distance(user_lat, user_lon, business.latitude, business.longitude)
    max_distance = 20.0  # 20km max for scoring
    distance_score = max(0, 1 - (distance / max_distance))

    # Relevance (based on review count as proxy for popularity)
    relevance_score = min(1, (business.rating_count or 0) / 100)

    # Base composite score
    base_score = (review_score * review_weight) + \
                 (rating_score * rating_weight) + \
                 (relevance_score * relevance_weight) + \
                 (distance_score * distance_weight)

    # Apply LLM semantic multiplier
    base_score *= semantic_multiplier

    # Apply confidence multiplier based on data source
    confidence = CONFIDENCE_MAP.get(business.rating_source, 0.3)
    final_score = base_score * confidence

    return round(final_score, 3)

def rank_businesses(businesses: list[Business], user_lat: float, user_lon: float, original_query: str = "") -> list[Business]:
    """Rank businesses by composite score with AI evaluation and confidence weighting."""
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
