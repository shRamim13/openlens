"""Module A: Intent Parser - Parse natural language to structured query"""
import os
import json
import re
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
import yaml

with open('config/settings.yaml') as f:
    config = yaml.safe_load(f)

llm = ChatGroq(
    groq_api_key=os.getenv('GROQ_API_KEY'),
    model=config['groq']['model'],
    temperature=config['groq']['temperature']
)

INTENT_PROMPT = PromptTemplate(
    input_variables=["query"],
    template="""You are a local search intent parser. Extract structured info from the user query.

Return ONLY a JSON object with these fields:
- category: The core type of place as a simple OSM-friendly noun. Examples:
  "sushi restaurant" -> "restaurant", "coffee" -> "cafe", "places for visiting" -> "attraction",
  "university" -> "university", "shoe store" -> "shop", "bakery" -> "bakery", "hotel" -> "hotel",
  "museum" -> "museum", "school" -> "school", "gym" -> "fitness_centre", "hospital" -> "hospital",
  "park" -> "park", "bar" -> "bar", "pharmacy" -> "pharmacy", "bookstore" -> "books",
  "dentist" -> "dentist", "hair salon" -> "hairdresser", "clothing" -> "clothes",
  "electronics" -> "electronics", "pet shop" -> "pet", "furniture" -> "furniture",
  "library" -> "library", "bank" -> "bank", "gas station" -> "fuel", "parking" -> "parking",
  "cinema" -> "cinema", "fast food" -> "fast_food", "ice cream" -> "ice_cream",
  "coworking" -> "coworking_space", "church/mosque/temple" -> "place_of_worship",
  "zoo" -> "zoo", "aquarium" -> "aquarium", "beach" -> "beach", "viewpoint" -> "viewpoint",
  "monument" -> "monument", "stadium" -> "stadium", "swimming pool" -> "swimming_pool",
  "playground" -> "playground", "campsite" -> "camp_site", "hostel" -> "hostel",
  "vet" -> "veterinary", "doctor" -> "doctors", "clinic" -> "clinic", "yoga" -> "yoga",
  "golf" -> "golf_course", "casino" -> "casino", "castle" -> "castle", "trail" -> "trail",
  "nature reserve" -> "nature_reserve", "palace" -> "palace", "cathedral" -> "cathedral",
  "airport" -> "aerodrome", "post office" -> "post_office", "laundry" -> "laundry",
  "car rental" -> "car_rental", "bicycle" -> "bicycle", "martial arts" -> "martial_arts",
  "bowling" -> "bowling_alley", "artwork/sculpture/statue" -> "artwork",
  "fishing" -> "fishing", "botanical garden" -> "botanical", "sports" -> "sports",
  "toys" -> "toys", "gift" -> "gift", "jewelry" -> "jewelry", "beauty" -> "beauty",
  "tattoo" -> "tattoo", "printing" -> "printing", "photography" -> "photography",
  "nightclub" -> "nightclub", "theatre" -> "theatre", "marketplace" -> "marketplace",
  "taxi" -> "taxi", "toilets" -> "toilets", "shelter" -> "shelter", "picnic" -> "picnic_site",
  "bbq" -> "bbq", "car_wash" -> "car_wash", "bus_stop" -> "bus_stop",
  If nothing matches, return the core noun as-is.
- count: Number of results wanted. Extract from "top N", "best N", "give me N". Default 5.
- radius_km: Search radius from "within N km" or "N km radius". Default 5.
- location: Explicit location mentioned. Format for geocoding. Null if "near me" or none.
- search_mode: "near" if user says "near me", "near X", "around X", "within X km". "in" if user says "in X", "at X", "of X". Default "near".
- filters: List from: "open_now", "highly_rated", "affordable", "free", "wheelchair", "outdoor", "indoor", "family_friendly". Empty list if none.
- sort_by: "rating" or "distance". Default "rating".

Query: {query}

Return just valid JSON. Example: {{"category": "attraction", "count": 3, "radius_km": 5, "location": "Cox's Bazar", "search_mode": "in", "filters": [], "sort_by": "rating"}}"""
)

chain = INTENT_PROMPT | llm

def parse_intent(user_query: str) -> dict:
    """Parse natural language query into structured format"""
    response = chain.invoke({"query": user_query})
    text = response.content.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    result = json.loads(text.strip())
    result.setdefault('count', 5)
    result.setdefault('radius_km', 5)
    result.setdefault('filters', [])
    result.setdefault('sort_by', 'rating')
    result.setdefault('search_mode', 'near')
    return result
