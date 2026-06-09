# LocalLens

AI-powered local discovery agent. Ask in plain English — find anything nearby.

> *"best coffee near Central Park"* → ranked results + AI summary + map

## Quick Start

```bash
pip install -r requirements.txt
echo "GROQ_API_KEY=your_key_here" > .env
streamlit run app.py
```

Get a free Groq API key at [console.groq.com](https://console.groq.com).

## Features

- **Natural Language Queries** — "top 5 tourist spots in Cox's Bazar", "vegan restaurants within 2km", "universities near me"
- **Auto Location** — detects your location via IP, or use any place name / coordinates
- **Smart Radius** — adjusts search range based on location type (neighbourhood=3km, city=15km, country=100km)
- **AI Ranking** — scores results by rating, relevance, and distance
- **AI Summary** — Groq LLM generates a natural language recommendation
- **Interactive Map** — results plotted on an interactive map
- **Sorting** — by score, rating, reviews, distance, or name
- **No Paid APIs** — OpenStreetMap + Nominatim + ip-api (all free)

## Commands

| Command | Description |
|---------|-------------|
| `streamlit run app.py` | Launch web UI |
| `uvicorn api.main:app --reload --port 8000` | Launch API server |
| `pytest tests/` | Run tests |

## Architecture

```
Query → Intent Parser (Groq LLM) → Location Resolver (Nominatim)
       → Search Agent (Overpass API) → Review Aggregator
       → Scoring Engine → LLM Summarizer → Results + Map
```

## Tech Stack

**Python 3.11+** · **Streamlit** · **FastAPI** · **LangChain** · **Groq API** · **OpenStreetMap** · **Pydantic**

## Project Structure

```
locallens/
├── app.py                      # Streamlit UI
├── config/settings.yaml        # App config
├── modules/
│   ├── a_intent_parser.py      # NL → structured query
│   ├── b_location_resolver.py  # Geocoding + IP location
│   ├── c_search_agent.py       # Overpass API search
│   ├── d_review_aggregator.py  # Ratings collection
│   ├── e_scoring_engine.py     # Ranking algorithm
│   └── f_llm_summarizer.py     # AI recommendation
└── models/
    └── business.py             # Pydantic models
```
