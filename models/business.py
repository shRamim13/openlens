from pydantic import BaseModel
from typing import Optional

class Business(BaseModel):
    """Business model from OpenStreetMap data"""
    osm_id: str
    name: str
    latitude: float
    longitude: float
    category: str
    tags: list[str] = []
    rating: Optional[float] = None
    rating_count: Optional[int] = None
    rating_source: str = "unknown"
    address: Optional[str] = None
    opening_hours: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    cuisine: Optional[str] = None
    description: Optional[str] = None
    distance_km: Optional[float] = None
    score: Optional[float] = None
    review_snippets: list[str] = []
    price: Optional[str] = None
    category_type: Optional[str] = None

class SearchQuery(BaseModel):
    """Structured search query"""
    category: str
    latitude: float
    longitude: float
    radius_km: float
    filters: dict = {}

class SearchResult(BaseModel):
    """Complete search result"""
    businesses: list[Business]
    query: SearchQuery
    summary: str
