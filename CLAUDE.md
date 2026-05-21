# LocalLens - AI-Powered Local Discovery Agent

## 📋 Project Overview

| Attribute | Value |
|-----------|-------|
| **Project Name** | LocalLens |
| **Type** | AI Agent / Web Application |
| **Core Functionality** | Natural language local business discovery with AI-powered search and summarization |
| **Target Users** | Office workers, tourists, local explorers |
| **Competition Readiness** | Yes - full pipeline, UI, API ready |

---

## 🎯 Problem Statement

Users want to find local businesses using plain English queries like "best coffee near Central Park" without knowing API syntax, search operators, or data sources. LocalLens handles the complexity behind a simple chat interface.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                           │
│                     (Streamlit / FastAPI)                       │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    A. Intent Parser                             │
│            (Groq LLM → Structured Search Query)                 │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                 B. Location Resolver                            │
│         (Nominatim / ip-api → lat/long + radius)                │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                  C. Search Agent                                 │
│              (Overpass API → OSM data)                          │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                 D. Review Aggregator                            │
│            (OSM ratings → normalized scores)                    │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                  E. Scoring Engine                              │
│          (Rating × Distance × Relevance → rank)                │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                 F. LLM Summarizer                                │
│            (Groq → natural language recommendation)             │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📦 Module Specifications

### A. Intent Parser
- **Input**: Natural language query (e.g., "best pizza places within 2km")
- **Output**: Structured `SearchQuery` (category, radius, filters)
- **Model**: Groq `llama-3.1-70b-versatile`
- **Prompt**: Extract business type, location, distance, preferences

### B. Location Resolver
- **Input**: Location string or implicit (user IP)
- **Output**: `(latitude, longitude, radius_km)`
- **Supported Formats**:
  - Place name: "Brooklyn, NY"
  - Coordinates: "40.7128,-74.0060"
  - Implicit: auto-detect via IP

### C. Search Agent
- **Input**: `(lat, lon, radius, category)`
- **Output**: List of `Business` objects with name, tags, rating
- **API**: Overpass API (OpenStreetMap)

### D. Review Aggregator
- **Input**: Raw OSM business data
- **Output**: Normalized ratings (0-5 scale)
- **Logic**: Map OSM rating tags to standardized score

### E. Scoring Engine
- **Input**: List of businesses + user preferences
- **Output**: Ranked list by score
- **Formula**: `score = (rating × 0.6) + (relevance × 0.3) + (distance_factor × 0.1)`

### F. LLM Summarizer
- **Input**: Ranked business list + user query context
- **Output**: Natural language recommendation paragraph
- **Model**: Groq `llama-3.1-70b-versatile`

---

## 🔧 Tech Stack

| Layer | Technology |
|-------|------------|
| **Language** | Python 3.11+ |
| **LLM** | Groq API (`llama-3.1-70b-versatile`) |
| **UI** | Streamlit |
| **API Server** | FastAPI + Uvicorn |
| **Data Sources** | OpenStreetMap, Nominatim, ip-api |
| **Agent Framework** | LangChain |
| **Validation** | Pydantic |
| **Configuration** | YAML (`config/settings.yaml`) |

---

## 🔑 Environment Variables

Create `.env` in project root:

```bash
# Groq API (free tier - no credit card)
GROQ_API_KEY=GROQ_API_KEY_PLACEHOLDER
```

**No other API keys required** - all data sources are free and open.

---

## 🚀 Development Commands

```bash
# Install all dependencies
pip install -r requirements.txt

# Run Streamlit UI (primary interface)
streamlit run app.py

# Run FastAPI server (for API access)
uvicorn api.main:app --reload --port 8000

# Run tests
pytest tests/

# Format code
black .
isort .
```

---

## 📁 Project Structure

```
locallens/
├── CLAUDE.md                    # This file
├── .env                         # API keys (not committed)
├── requirements.txt             # Python dependencies
├── pyproject.toml               # Project config
├── config/
│   └── settings.yaml            # App configuration
├── app.py                       # Streamlit UI entry
├── api/
│   └── main.py                  # FastAPI server
├── modules/
│   ├── __init__.py
│   ├── a_intent_parser.py       # Module A
│   ├── b_location_resolver.py   # Module B
│   ├── c_search_agent.py         # Module C
│   ├── d_review_aggregator.py   # Module D
│   ├── e_scoring_engine.py      # Module E
│   ├── f_llm_summarizer.py      # Module F
│   └── g_api_interface.py        # Module G
├── models/
│   ├── __init__.py
│   ├── business.py              # Pydantic models
│   └── search_query.py
├── utils/
│   ├── __init__.py
│   ├── http_client.py            # API HTTP wrapper
│   └── cache.py                  # Optional caching
├── data/
│   └── cache/                   # Local cache storage
└── tests/
    ├── __init__.py
    └── test_modules.py
```

---

## ⏱️ Timeline (7-8 Hours)

| Phase | Time | Deliverable |
|-------|------|-------------|
| 1. Setup | 30 min | Project structure, dependencies |
| 2. Core Modules | 2 hr | A + B + C (parser, geocoding, search) |
| 3. Scoring + Summarizer | 1.5 hr | D + E + F (ranking, LLM) |
| 4. UI Integration | 2 hr | Streamlit app + FastAPI |
| 5. Testing + Polish | 1 hr | Bug fixes, edge cases |
| 6. Demo Prep | 30 min | README, demo scenarios |

---

## 🎯 Demo Scenarios

Prepare these for competition demo:

1. **Basic Search**: "find coffee shops in Manhattan"
2. **Coordinates**: "pizza near 40.7580,-73.9855"
3. **Radius**: "restaurants within 5km of me"
4. **Preferences**: "vegan options with high ratings"

---

## ✅ Success Criteria

- [ ] User can enter natural language query
- [ ] Location auto-detected or manually specified
- [ ] Results shown with ratings and distances
- [ ] LLM generates natural summary
- [ ] Works on local machine without paid APIs
- [ ] Clean UI with demo-ready aesthetics

---

## 📚 External Resources

- Groq API: https://console.groq.com/
- Overpass API: https://overpass-api.de/
- OpenStreetMap: https://www.openstreetmap.org/
- Nominatim: https://nominatim.openstreetmap.org/

---

*Generated for Office Competition Demo - 2026*