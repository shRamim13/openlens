"""LocalLens - AI-Powered Local Discovery Agent"""
import streamlit as st
import asyncio
import os
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
from modules.a_intent_parser import parse_intent
from modules.b_location_resolver import resolve_location
from modules.c_search_agent import search_businesses
from modules.d_review_aggregator import fetch_reviews
from modules.e_scoring_engine import rank_businesses
from modules.f_llm_summarizer import summarize_results

st.set_page_config(
    page_title="LocalLens",
    page_icon="🔍",
    layout="wide"
)

st.markdown("""
<style>
    .main-header {
        font-size: 42px;
        font-weight: 800;
        background: linear-gradient(90deg, #00d4ff, #7c3aed);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 8px;
    }
    .subtitle {
        text-align: center;
        color: #888;
        margin-bottom: 30px;
        font-size: 16px;
    }
    .result-card {
        background: #1e1e2e;
        border-radius: 12px;
        padding: 16px;
        margin: 8px 0;
        border: 1px solid #333;
    }
    .result-card:hover {
        border-color: #7c3aed;
    }
    .biz-name {
        font-size: 18px;
        font-weight: 700;
        color: #fff;
    }
    .biz-detail {
        color: #aaa;
        font-size: 13px;
    }
    .score-badge {
        background: linear-gradient(90deg, #00d4ff, #7c3aed);
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 14px;
    }
    .map-link {
        color: #00d4ff;
        text-decoration: none;
        font-size: 13px;
    }
    .map-link:hover {
        text-decoration: underline;
    }
    .tag {
        display: inline-block;
        background: #2a2a3e;
        color: #ccc;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 11px;
        margin-right: 4px;
    }
    .review-snippet {
        background: #161625;
        border-left: 3px solid #7c3aed;
        padding: 10px 14px;
        margin: 8px 0;
        border-radius: 0 8px 8px 0;
        color: #ccc;
        font-size: 13px;
        font-style: italic;
    }
    .review-author {
        color: #888;
        font-size: 11px;
        font-style: normal;
        margin-top: 4px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">LocalLens</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">AI-Powered Local Discovery — Ask anything, find anything</div>', unsafe_allow_html=True)

query = st.text_input(
    "What are you looking for?",
    placeholder='e.g., "top 5 tourist spots in Cox\'s Bazar" or "best coffee near me" or "universities in LA"',
    label_visibility="collapsed"
)

if query:
    with st.status("Searching...", expanded=True) as status:
        try:
            status.write("🔍 Parsing your query...")
            intent = parse_intent(query)
            category = intent.get('category', 'restaurant')
            count = intent.get('count', 5)
            requested_radius = intent.get('radius_km', 5)
            location_name = intent.get('location')
            filters = intent.get('filters', [])
            sort_by = intent.get('sort_by', 'rating')
            search_mode = intent.get('search_mode', 'near')

            mode_label = f"in **{location_name}** (area-wide)" if search_mode == "in" and location_name else f"near **{location_name}**" if location_name else "near you"
            status.write(f"✅ Found: **{category}** × {count} results {mode_label}")

            status.write("📍 Resolving location...")
            loc_query = location_name if location_name else query
            loc_result = asyncio.run(resolve_location(loc_query, search_mode))

            radius = loc_result.get('radius_km', requested_radius)
            loc_type = loc_result.get('location_type', 'area')
            type_emoji = {'neighbourhood': '🏘️', 'suburb': '🏘️', 'city_district': '🏙️', 'town': '🏘️', 'city': '🏙️', 'county': '🗺️', 'district': '🗺️', 'state': '🌍', 'country': '🌍', 'region': '🌍'}
            emoji = type_emoji.get(loc_type, '📍')
            status.write(f"✅ {emoji} {loc_result['place_name']} ({loc_type}) — searching {radius}km radius")

            businesses = asyncio.run(search_businesses(
                lat=loc_result['lat'],
                lon=loc_result['lon'],
                radius_km=radius,
                category=category,
                location_type=loc_type,
                location_name=loc_result.get('place_name', location_name or ''),
            ))

            status.write(f"✅ Found {len(businesses)} places")

            status.write("🔎 Searching for ratings...")
            businesses = asyncio.run(fetch_reviews(businesses, location_name or loc_result.get('place_name', '')))
            found_ratings = sum(1 for b in businesses if b.rating_source == 'duckduckgo')
            # status.write(f"✅ Found ratings for {found_ratings}/{len(businesses)} places")

            status.write("📊 Ranking results...")
            lat_for_rank = loc_result['lat']
            lon_for_rank = loc_result['lon']
            ranked = rank_businesses(businesses, loc_result['lat'], loc_result['lon'], original_query=query)
            status.write(f"✅ Ranked {len(ranked)} results")

            status.write("✍️ Generating summary...")
            summary = summarize_results(query, ranked)
            status.update(label="Search Complete!", state="complete", expanded=False)

            # Summary
            st.markdown("### 💡 AI Recommendation")
            st.info(summary)

            # Map
            if ranked:
                st.markdown("### 🗺️ Results Map")
                map_data = pd.DataFrame([{
                    'lat': b.latitude,
                    'lon': b.longitude,
                    'name': b.name
                } for b in ranked])
                st.map(map_data, zoom=12)

            # Sort controls
            sort_options = {
                "By Score (Recommended)": "score",
                "By Most Reviews": "reviews",
                "By Rating": "rating",
                "By Distance": "distance",
                "By Name": "name"
            }
            sort_choice = st.selectbox("Sort by:", list(sort_options.keys()), index=0)

            sorted_results = list(ranked)
            sort_key = sort_options[sort_choice]
            if sort_key == "reviews":
                sorted_results.sort(key=lambda b: b.rating_count or 0, reverse=True)
            elif sort_key == "distance":
                sorted_results.sort(key=lambda b: b.distance_km or 999)
            elif sort_key == "rating":
                sorted_results.sort(key=lambda b: b.rating or 0, reverse=True)
            elif sort_key == "name":
                sorted_results.sort(key=lambda b: b.name)

            # Results
            st.markdown(f"### 🏪 Top {count} Results")
            for i, biz in enumerate(sorted_results[:count], 1):
                map_url = f"https://www.google.com/maps?q={biz.latitude},{biz.longitude}"
                osm_url = f"https://www.openstreetmap.org/?mlat={biz.latitude}&mlon={biz.longitude}#map=18/{biz.latitude}/{biz.longitude}"

                with st.container():
                    col1, col2, col3 = st.columns([5, 1, 1])
                    with col1:
                        st.markdown(f'<div class="biz-name">{i}. {biz.name}</div>', unsafe_allow_html=True)
                        if biz.address:
                            st.markdown(f'<div class="biz-detail">📍 {biz.address}</div>', unsafe_allow_html=True)
                        if biz.cuisine:
                            st.markdown(f'<div class="biz-detail">🍽️ Cuisine: {biz.cuisine}</div>', unsafe_allow_html=True)
                        if biz.opening_hours:
                            st.markdown(f'<div class="biz-detail">🕐 Hours: {biz.opening_hours}</div>', unsafe_allow_html=True)
                        if biz.phone:
                            st.markdown(f'<div class="biz-detail">📞 {biz.phone}</div>', unsafe_allow_html=True)
                        if biz.website:
                            st.markdown(f'<div class="biz-detail">🌐 <a href="{biz.website}" target="_blank" style="color:#00d4ff">{biz.website}</a></div>', unsafe_allow_html=True)
                        if biz.tags:
                            tag_html = " ".join([f'<span class="tag">{t}</span>' for t in biz.tags[:3]])
                            st.markdown(tag_html, unsafe_allow_html=True)
                        st.markdown(f'<a href="{map_url}" target="_blank" class="map-link">📍 Google Maps</a> · <a href="{osm_url}" target="_blank" class="map-link">🗺️ OpenStreetMap</a>', unsafe_allow_html=True)
                    with col2:
                        rating_label = f"{biz.rating}/5" if biz.rating else "N/A"
                        source_badge = {'google_maps': '✅', 'ai_estimated': '⚠️', 'osm_tag': '📍', 'estimated': '❓', 'unknown': '❓'}
                        badge = source_badge.get(biz.rating_source, '❓')
                        st.metric("Rating", f"{rating_label} {badge}")
                    with col3:
                        st.metric("Distance", f"{biz.distance_km:.1f} km" if biz.distance_km else "N/A")

                    # Review snippet
                    if biz.review_snippets:
                        for snippet in biz.review_snippets[:2]:
                            stars = "⭐" * int(biz.rating or 4)
                            st.markdown(f"""
<div class="review-snippet">
    {stars} "{snippet}"
    <div class="review-author">— Found via web search</div>
</div>
""", unsafe_allow_html=True)
                    elif biz.rating:
                        stars = "⭐" * int(biz.rating)
                        st.markdown(f'<div class="review-snippet">{stars} Rating: {biz.rating}/5 <span class="review-author">({biz.rating_source})</span></div>', unsafe_allow_html=True)

                    st.divider()

            if not ranked:
                st.warning("No businesses found. Try a different search term or location.")

        except Exception as e:
            status.update(label=f"Error: {str(e)}", state="error", expanded=True)

st.markdown("---")
st.markdown('<div style="text-align: center; color: #666;"><small>Powered by Groq LLM • OpenStreetMap Data</small></div>', unsafe_allow_html=True)
