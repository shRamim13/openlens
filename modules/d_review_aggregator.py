"""Module D: Review Aggregator - Skip if already has Google Maps rating"""
import json
import asyncio
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from models.business import Business

load_dotenv()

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
    """Only rate businesses that don't already have Google Maps ratings."""
    if not businesses:
        return businesses

    # Skip businesses that already have real Google Maps data
    need_rating = [b for b in businesses if b.rating_source != 'google_maps']
    has_real = len(businesses) - len(need_rating)

    if has_real:
        print(f"Skipping {has_real} businesses with real Google Maps ratings")

    if not need_rating:
        return businesses

    # Use Groq LLM for businesses without real ratings
    try:
        places_str = "\n".join([
            f"{i+1}. {b.name}, {location_name} - {b.category}"
            for i, b in enumerate(need_rating)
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
        
        for biz in need_rating:
            for item in ratings_data:
                if item['name'].lower() in biz.name.lower() or biz.name.lower() in item['name'].lower():
                    biz.rating = item['rating']
                    biz.rating_count = item.get('review_count', 50)
                    biz.rating_source = 'ai_estimated'
                    break
    except Exception as e:
        print(f"Groq rating estimation failed: {e}")

    return businesses
