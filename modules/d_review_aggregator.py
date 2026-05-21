"""Module D: Review Aggregator - Get real ratings from Google Maps via SerpAPI + Groq fallback"""
import httpx
import json
import asyncio
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from models.business import Business

load_dotenv()

SERPAPI_KEY = "98b8042cbf1e9c67dd740efadb7245c794046694f6d46469bae27093683ca583"
SERPAPI_URL = "https://serpapi.com/search.json"

llm = ChatGroq(
    groq_api_key=os.getenv('GROQ_API_KEY'),
    model='llama-3.3-70b-versatile',
    temperature=0.1
)

RATING_PROMPT = PromptTemplate(
    input_variables=["places"],
    template="""You are a local knowledge expert. Estimate realistic ratings (out of 5) for these places based on their known reputation.

Places:
{places}

Return ONLY a JSON array. Each item: {{"name": "exact name", "rating": 4.2, "review_count": 1500}}
If you don't know a place, estimate based on its type and location."""
)

async def fetch_reviews(businesses: list[Business], location_name: str = "") -> list[Business]:
    """Get real ratings from Google Maps via SerpAPI, fallback to Groq LLM."""
    if not businesses:
        return businesses

    # Phase 1: Try SerpAPI for all businesses
    batch_size = 3
    found_count = 0
    not_found = []

    for i in range(0, len(businesses), batch_size):
        batch = businesses[i:i+batch_size]
        tasks = [_search_serpapi(biz, location_name) for biz in batch]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for biz, result in zip(batch, results):
            if isinstance(result, dict) and result.get('rating'):
                biz.rating = result['rating']
                biz.rating_count = result.get('reviews', biz.rating_count)
                biz.rating_source = 'google_maps'
                biz.review_snippets = result.get('snippets', [])
                biz.address = result.get('address') or biz.address
                biz.phone = result.get('phone') or biz.phone
                biz.website = result.get('website') or biz.website
                biz.opening_hours = result.get('hours') or biz.opening_hours
                biz.price = result.get('price')
                biz.category_type = result.get('type')
                found_count += 1
            else:
                not_found.append(biz)
            
            await asyncio.sleep(0.5)

    # Phase 2: Fallback to Groq LLM for places SerpAPI couldn't find
    if not_found:
        try:
            places_str = "\n".join([
                f"{i+1}. {b.name}, {location_name} - {b.category}"
                for i, b in enumerate(not_found)
            ])
            chain = RATING_PROMPT | llm
            response = chain.invoke({"places": places_str})
            
            text = response.content.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
            
            ratings_data = json.loads(text.strip())
            
            for biz in not_found:
                for item in ratings_data:
                    if item['name'].lower() in biz.name.lower() or biz.name.lower() in item['name'].lower():
                        biz.rating = item['rating']
                        biz.rating_count = item.get('review_count', 50)
                        biz.rating_source = 'ai_estimated'
                        break
        except Exception as e:
            print(f"Groq fallback failed: {e}")

    return businesses

async def _search_serpapi(biz: Business, location_name: str) -> dict:
    """Search Google Maps via SerpAPI for a business rating."""
    query = f"{biz.name} {location_name}" if location_name else biz.name
    
    params = {
        'engine': 'google_maps',
        'q': query,
        'type': 'search',
        'api_key': SERPAPI_KEY,
    }

    async with httpx.AsyncClient() as client:
        resp = await client.get(SERPAPI_URL, params=params, timeout=15.0)
        
        if resp.status_code != 200:
            return {}

        data = resp.json()
        place = None

        # Case 1: local_results (list of places)
        local_results = data.get('local_results')
        if local_results and isinstance(local_results, list) and len(local_results) > 0:
            place = local_results[0]

        # Case 2: place_results (single place)
        if not place:
            place_results = data.get('place_results')
            if place_results and isinstance(place_results, dict):
                # Only use if it has a rating
                if place_results.get('rating'):
                    place = place_results

        if not place:
            return {}

        rating = place.get('rating')
        if not rating:
            return {}

        reviews = place.get('reviews')
        snippets = []
        user_reviews = place.get('user_reviews', [])
        if user_reviews:
            for review in user_reviews[:3]:
                snippet = review.get('snippet', '')
                if snippet:
                    snippets.append(snippet)

        return {
            'rating': float(rating),
            'reviews': int(reviews) if reviews else None,
            'source': 'google_maps',
            'snippets': snippets,
            'address': place.get('address'),
            'phone': place.get('phone'),
            'website': place.get('website'),
            'hours': place.get('hours'),
            'price': place.get('price'),
            'type': place.get('type'),
        }
