"""Module F: LLM Summarizer - Generate natural language summary"""
import os
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from models.business import Business
import yaml

with open('config/settings.yaml') as f:
    config = yaml.safe_load(f)

llm = ChatGroq(
    groq_api_key=os.getenv('GROQ_API_KEY'),
    model=config['groq']['model'],
    temperature=0.8
)

SUMMARY_PROMPT = PromptTemplate(
    input_variables=["query", "results"],
    template="""You are a helpful local guide. Based on the user's search query and results, provide a friendly recommendation summary.

User Query: {query}

Results (top 5):
{results}

Write a 2-3 sentence recommendation highlighting the top choices and why they're good options. Be conversational and helpful."""
)

chain = SUMMARY_PROMPT | llm

def summarize_results(query: str, businesses: list[Business]) -> str:
    """Generate natural language summary"""
    if not businesses:
        return "No results found for your search. Try a different location or category."

    results_str = "\n".join([
        f"- {b.name} (Rating: {b.rating}/5, Distance: {b.distance_km or '?'} km, Score: {b.score or '?'})"
        for b in businesses[:5]
    ])

    response = chain.invoke({"query": query, "results": results_str})
    return response.content.strip()
