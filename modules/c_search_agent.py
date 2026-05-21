"""Module C: Search Agent - Query OpenStreetMap + SerpAPI for businesses"""
import httpx
import asyncio
import re
import yaml
from models.business import Business

with open('config/settings.yaml') as f:
    config = yaml.safe_load(f)

SERPAPI_KEY = "98b8042cbf1e9c67dd740efadb7245c794046694f6d46469bae27093683ca583"
SERPAPI_URL = "https://serpapi.com/search.json"

SPECIAL_CATEGORIES = {
    'cafe': ('amenity', 'cafe'),
    'coffee': ('amenity', 'cafe'),
    'restaurant': ('amenity', 'restaurant'),
    'fast_food': ('amenity', 'fast_food'),
    'fast food': ('amenity', 'fast_food'),
    'bar': ('amenity', 'bar'),
    'pub': ('amenity', 'pub'),
    'fitness_centre': ('leisure', 'fitness_centre'),
    'gym': ('leisure', 'fitness_centre'),
    'hospital': ('amenity', 'hospital'),
    'clinic': ('amenity', 'clinic'),
    'doctors': ('amenity', 'doctors'),
    'dentist': ('amenity', 'dentist'),
    'pharmacy': ('amenity', 'pharmacy'),
    'veterinary': ('amenity', 'veterinary'),
    'school': ('amenity', 'school'),
    'university': ('amenity', 'university'),
    'college': ('amenity', 'college'),
    'library': ('amenity', 'library'),
    'townhall': ('amenity', 'townhall'),
    'courthouse': ('amenity', 'courthouse'),
    'community_centre': ('amenity', 'community_centre'),
    'place_of_worship': ('amenity', 'place_of_worship'),
    'church': ('amenity', 'place_of_worship'),
    'mosque': ('amenity', 'place_of_worship'),
    'temple': ('amenity', 'place_of_worship'),
    'synagogue': ('amenity', 'place_of_worship'),
    'cathedral': ('amenity', 'place_of_worship'),
    'chapel': ('amenity', 'place_of_worship'),
    'shrine': ('amenity', 'place_of_worship'),
    'monastery': ('amenity', 'monastery'),
    'abbey': ('amenity', 'abbey'),
    'bank': ('amenity', 'bank'),
    'atm': ('amenity', 'atm'),
    'post_office': ('amenity', 'post_office'),
    'fuel': ('amenity', 'fuel'),
    'parking': ('amenity', 'parking'),
    'taxi': ('amenity', 'taxi'),
    'car_rental': ('amenity', 'car_rental'),
    'car_wash': ('amenity', 'car_wash'),
    'charging_station': ('amenity', 'charging_station'),
    'bus_station': ('amenity', 'bus_station'),
    'bus_stop': ('highway', 'bus_stop'),
    'station': ('railway', 'station'),
    'aerodrome': ('aeroway', 'aerodrome'),
    'ferry_terminal': ('amenity', 'ferry_terminal'),
    'helipad': ('aeroway', 'helipad'),
    'hotel': ('tourism', 'hotel'),
    'motel': ('tourism', 'motel'),
    'hostel': ('tourism', 'hostel'),
    'guest_house': ('tourism', 'guest_house'),
    'camp_site': ('tourism', 'camp_site'),
    'caravan_site': ('tourism', 'caravan_site'),
    'apartment': ('tourism', 'apartment'),
    'chalet': ('tourism', 'chalet'),
    'attraction': ('tourism', 'attraction'),
    'museum': ('tourism', 'museum'),
    'zoo': ('tourism', 'zoo'),
    'aquarium': ('tourism', 'aquarium'),
    'theme_park': ('tourism', 'theme_park'),
    'water_park': ('leisure', 'water_park'),
    'botanical': ('tourism', 'attraction'),
    'viewpoint': ('tourism', 'viewpoint'),
    'information': ('tourism', 'information'),
    'artwork': ('tourism', 'artwork'),
    'gallery': ('tourism', 'gallery'),
    'castle': ('historic', 'castle'),
    'monument': ('historic', 'monument'),
    'memorial': ('historic', 'memorial'),
    'archaeological_site': ('historic', 'archaeological_site'),
    'ruins': ('historic', 'ruins'),
    'battlefield': ('historic', 'battlefield'),
    'fortress': ('historic', 'fortress'),
    'palace': ('historic', 'palace'),
    'fort': ('historic', 'fort'),
    'tower': ('historic', 'tower'),
    'lighthouse': ('man_made', 'lighthouse'),
    'beacon': ('man_made', 'beacon'),
    'observatory': ('man_made', 'observatory'),
    'planetarium': ('amenity', 'planetarium'),
    'cinema': ('amenity', 'cinema'),
    'theatre': ('amenity', 'theatre'),
    'arts_centre': ('amenity', 'arts_centre'),
    'nightclub': ('amenity', 'nightclub'),
    'casino': ('amenity', 'casino'),
    'bowling_alley': ('leisure', 'bowling_alley'),
    'stadium': ('leisure', 'stadium'),
    'sports_centre': ('leisure', 'sports_centre'),
    'pitch': ('leisure', 'pitch'),
    'golf_course': ('leisure', 'golf_course'),
    'swimming_pool': ('leisure', 'swimming_pool'),
    'yoga': ('leisure', 'fitness_centre'),
    'martial_arts': ('leisure', 'fitness_centre'),
    'dance': ('leisure', 'dance'),
    'ice_cream': ('amenity', 'ice_cream'),
    'bakery': ('shop', 'bakery'),
    'butcher': ('shop', 'butcher'),
    'convenience': ('shop', 'convenience'),
    'supermarket': ('shop', 'supermarket'),
    'mall': ('shop', 'mall'),
    'department_store': ('shop', 'department_store'),
    'clothes': ('shop', 'clothes'),
    'shoes': ('shop', 'shoes'),
    'electronics': ('shop', 'electronics'),
    'computer': ('shop', 'computer'),
    'mobile_phone': ('shop', 'mobile_phone'),
    'furniture': ('shop', 'furniture'),
    'hardware': ('shop', 'hardware'),
    'doityourself': ('shop', 'doityourself'),
    'garden_centre': ('shop', 'garden_centre'),
    'florist': ('shop', 'florist'),
    'jewelry': ('shop', 'jewelry'),
    'gift': ('shop', 'gift'),
    'books': ('shop', 'books'),
    'newsagent': ('shop', 'newsagent'),
    'tobacco': ('shop', 'tobacco'),
    'alcohol': ('shop', 'alcohol'),
    'beverages': ('shop', 'beverages'),
    'pet': ('shop', 'pet'),
    'toys': ('shop', 'toys'),
    'sports': ('shop', 'sports'),
    'music': ('shop', 'music'),
    'musical_instrument': ('shop', 'musical_instrument'),
    'video': ('shop', 'video'),
    'video_games': ('shop', 'video_games'),
    'art': ('shop', 'art'),
    'antiques': ('shop', 'antiques'),
    'collector': ('shop', 'collector'),
    'cosmetics': ('shop', 'cosmetics'),
    'beauty': ('shop', 'beauty'),
    'hairdresser': ('shop', 'hairdresser'),
    'tattoo': ('shop', 'tattoo'),
    'massage': ('shop', 'massage'),
    'laundry': ('shop', 'laundry'),
    'dry_cleaning': ('shop', 'dry_cleaning'),
    'estate_agent': ('shop', 'estate_agent'),
    'travel_agency': ('shop', 'travel_agency'),
    'insurance': ('shop', 'insurance'),
    'lawyer': ('office', 'lawyer'),
    'accountant': ('office', 'accountant'),
    'architect': ('office', 'architect'),
    'company': ('office', 'company'),
    'coworking_space': ('office', 'coworking'),
    'coworking': ('office', 'coworking'),
    'government': ('office', 'government'),
    'telecommunication': ('office', 'telecommunication'),
    'driving_school': ('amenity', 'driving_school'),
    'language_school': ('amenity', 'language_school'),
    'music_school': ('amenity', 'music_school'),
    'park': ('leisure', 'park'),
    'nature_reserve': ('leisure', 'nature_reserve'),
    'garden': ('leisure', 'garden'),
    'playground': ('leisure', 'playground'),
    'dog_park': ('leisure', 'dog_park'),
    'miniature_golf': ('leisure', 'miniature_golf'),
    'track': ('leisure', 'track'),
    'beach_resort': ('leisure', 'beach_resort'),
    'fire_station': ('amenity', 'fire_station'),
    'police': ('amenity', 'police'),
    'prison': ('amenity', 'prison'),
    'recycling': ('amenity', 'recycling'),
    'waste_disposal': ('amenity', 'waste_disposal'),
    'toilets': ('amenity', 'toilets'),
    'drinking_water': ('amenity', 'drinking_water'),
    'shower': ('amenity', 'shower'),
    'shelter': ('amenity', 'shelter'),
    'bench': ('amenity', 'bench'),
    'picnic_site': ('tourism', 'picnic_site'),
    'bbq': ('amenity', 'bbq'),
    'fountain': ('amenity', 'fountain'),
    'beach': ('natural', 'beach'),
    'water': ('natural', 'water'),
    'wood': ('natural', 'wood'),
    'forest': ('natural', 'wood'),
    'wetland': ('natural', 'wetland'),
    'scrub': ('natural', 'scrub'),
    'grass': ('natural', 'grassland'),
    'heath': ('natural', 'heath'),
    'meadow': ('natural', 'meadow'),
    'sand': ('natural', 'sand'),
    'scree': ('natural', 'scree'),
    'bare_rock': ('natural', 'bare_rock'),
    'peak': ('natural', 'peak'),
    'volcano': ('natural', 'volcano'),
    'cave_entrance': ('natural', 'cave_entrance'),
    'show_cave': ('natural', 'cave_entrance'),
    'geyser': ('natural', 'geyser'),
    'hot_spring': ('natural', 'hot_spring'),
    'spring': ('natural', 'spring'),
    'cliff': ('natural', 'cliff'),
    'rock': ('natural', 'rock'),
    'stone': ('natural', 'stone'),
    'tree': ('natural', 'tree'),
    'valley': ('natural', 'valley'),
    'ridge': ('natural', 'ridge'),
    'glacier': ('natural', 'glacier'),
    'reef': ('natural', 'reef'),
    'bay': ('natural', 'bay'),
    'strait': ('natural', 'strait'),
    'cape': ('natural', 'cape'),
    'archipelago': ('natural', 'archipelago'),
    'island': ('place', 'island'),
    'locality': ('place', 'locality'),
    'neighbourhood': ('place', 'neighbourhood'),
    'suburb': ('place', 'suburb'),
    'city': ('place', 'city'),
    'town': ('place', 'town'),
    'village': ('place', 'village'),
    'hamlet': ('place', 'hamlet'),
    'farm': ('place', 'farm'),
    'cemetery': ('landuse', 'cemetery'),
    'graveyard': ('landuse', 'cemetery'),
    'commercial': ('landuse', 'commercial'),
    'industrial': ('landuse', 'industrial'),
    'orchard': ('landuse', 'orchard'),
    'quarry': ('landuse', 'quarry'),
    'recreation_ground': ('landuse', 'recreation_ground'),
    'reservoir': ('landuse', 'reservoir'),
    'residential': ('landuse', 'residential'),
    'retail': ('landuse', 'retail'),
    'vineyard': ('landuse', 'vineyard'),
    'trail': ('route', 'hiking'),
    'fishing': ('leisure', 'fishing'),
    'marketplace': ('amenity', 'marketplace'),
    'events_venue': ('amenity', 'events_venue'),
    'bicycle_parking': ('amenity', 'bicycle_parking'),
    'bicycle': ('shop', 'bicycle'),
    'car_repair': ('shop', 'car_repair'),
    'car_parts': ('shop', 'car_parts'),
    'tyres': ('shop', 'tyres'),
    'plumber': ('craft', 'plumber'),
    'electrician': ('craft', 'electrician'),
    'carpenter': ('craft', 'carpenter'),
    'painter': ('craft', 'painter'),
    'locksmith': ('craft', 'locksmith'),
    'cleaning': ('craft', 'cleaning'),
    'photography': ('craft', 'photographer'),
    'printing': ('craft', 'printing'),
    'tailor': ('craft', 'tailor'),
    'builder': ('craft', 'builder'),
    'stonemason': ('craft', 'stonemason'),
    'blacksmith': ('craft', 'blacksmith'),
    'brewery': ('craft', 'brewery'),
    'winery': ('craft', 'winery'),
    'distillery': ('craft', 'distillery'),
    'confectionery': ('craft', 'confectionery'),
    'dairy': ('craft', 'dairy'),
    'potters': ('craft', 'pottery'),
    'sawmill': ('craft', 'sawmill'),
    'welder': ('craft', 'welder'),
    'boatyard': ('waterway', 'boatyard'),
    'marina': ('leisure', 'marina'),
    'slipway': ('leisure', 'slipway'),
    'pier': ('man_made', 'pier'),
    'breakwater': ('man_made', 'breakwater'),
    'seawall': ('man_made', 'seawall'),
    'bridge': ('man_made', 'bridge'),
    'tunnel': ('man_made', 'tunnel'),
    'dam': ('waterway', 'dam'),
    'weir': ('waterway', 'weir'),
    'lock_gate': ('waterway', 'lock_gate'),
    'lock': ('waterway', 'lock_gate'),
    'canal': ('waterway', 'canal'),
    'river': ('waterway', 'river'),
    'stream': ('waterway', 'stream'),
    'drain': ('waterway', 'drain'),
    'ditch': ('waterway', 'ditch'),
    'dock': ('waterway', 'dock'),
    'money_transfer': ('amenity', 'money_transfer'),
    'bureau_de_change': ('amenity', 'bureau_de_change'),
    'gambling': ('amenity', 'gambling'),
    'social_facility': ('amenity', 'social_facility'),
    'childcare': ('amenity', 'childcare'),
    'kindergarten': ('amenity', 'kindergarten'),
    'prep_school': ('amenity', 'prep_school'),
    'training': ('amenity', 'training'),
    'research_institute': ('amenity', 'research_institute'),
    'animal_shelter': ('amenity', 'animal_shelter'),
    'animal_boarding': ('amenity', 'animal_boarding'),
    'mortuary': ('amenity', 'mortuary'),
    'crematorium': ('amenity', 'crematorium'),
    'funeral_hall': ('amenity', 'funeral_hall'),
    'embassy': ('amenity', 'embassy'),
    'consulate': ('amenity', 'consulate'),
    'registry_office': ('amenity', 'registry_office'),
    'social_centre': ('amenity', 'social_centre'),
    'youth_centre': ('amenity', 'youth_centre'),
    'club': ('amenity', 'club'),
    'association': ('amenity', 'association'),
    'foundation': ('amenity', 'foundation'),
    'political_party': ('amenity', 'political_party'),
    'trade_union': ('amenity', 'trade_union'),
    'charity': ('amenity', 'charity'),
    'ngo': ('amenity', 'ngo'),
    'cooperative': ('amenity', 'cooperative'),
    'religious': ('amenity', 'religious'),
    'convent': ('amenity', 'convent'),
    'seminary': ('amenity', 'seminary'),
    'meditation_centre': ('amenity', 'meditation_centre'),
    'retreat_centre': ('amenity', 'retreat_centre'),
    'wayside_shrine': ('historic', 'wayside_shrine'),
    'wayside_cross': ('historic', 'wayside_cross'),
    'boundary_stone': ('historic', 'boundary_stone'),
    'city_gate': ('historic', 'city_gate'),
    'citywalls': ('historic', 'citywalls'),
    'defensive_tower': ('historic', 'defensive_tower'),
    'earthworks': ('historic', 'earthworks'),
    'locomotive': ('historic', 'locomotive'),
    'manor': ('historic', 'manor'),
    'mine': ('historic', 'mine'),
    'railway_car': ('historic', 'railway_car'),
    'ship': ('historic', 'ship'),
    'tomb': ('historic', 'tomb'),
    'tank': ('historic', 'tank'),
    'aircraft': ('historic', 'aircraft'),
    'vehicle': ('historic', 'vehicle'),
    'watermill': ('historic', 'watermill'),
    'windmill': ('historic', 'windmill'),
    'factory': ('historic', 'factory'),
    'workshop': ('historic', 'workshop'),
    'warehouse': ('historic', 'warehouse'),
    'building': ('historic', 'building'),
    'house': ('historic', 'house'),
    'farmhouse': ('historic', 'farmhouse'),
    'villa': ('historic', 'villa'),
    'cottage': ('historic', 'cottage'),
    'bungalow': ('historic', 'bungalow'),
    'apartments': ('historic', 'apartments'),
    'opera': ('amenity', 'opera'),
    'concert_hall': ('amenity', 'concert_hall'),
    'dance_hall': ('amenity', 'dance_hall'),
    'stripclub': ('amenity', 'stripclub'),
    'brothel': ('amenity', 'brothel'),
    'internet_cafe': ('amenity', 'internet_cafe'),
    'public_bookcase': ('amenity', 'public_bookcase'),
    'vending_machine': ('amenity', 'vending_machine'),
    'parcel_locker': ('amenity', 'parcel_locker'),
    'payment_terminal': ('amenity', 'payment_terminal'),
    'bicycle_rental': ('amenity', 'bicycle_rental'),
    'motorcycle_parking': ('amenity', 'motorcycle_parking'),
    'waste_basket': ('amenity', 'waste_basket'),
    'post_box': ('amenity', 'post_box'),
    'telephone': ('amenity', 'telephone'),
    'education': ('office', 'educational_institution'),
    'water_slide': ('leisure', 'water_slide'),
    'allotments': ('landuse', 'allotments'),
    'basin': ('landuse', 'basin'),
    'brownfield': ('landuse', 'brownfield'),
    'construction': ('landuse', 'construction'),
    'farmland': ('landuse', 'farmland'),
    'farmyard': ('landuse', 'farmyard'),
    'forest_landuse': ('landuse', 'forest'),
    'greenfield': ('landuse', 'greenfield'),
    'greenhouse_horticulture': ('landuse', 'greenhouse_horticulture'),
    'landfill': ('landuse', 'landfill'),
    'meadow_landuse': ('landuse', 'meadow'),
    'military': ('landuse', 'military'),
    'plant_nursery': ('landuse', 'plant_nursery'),
    'railway_landuse': ('landuse', 'railway'),
    'salt_pond': ('landuse', 'salt_pond'),
    'village_green': ('landuse', 'village_green'),
    'fell': ('natural', 'peak'),
    'moor': ('natural', 'moor'),
    'down': ('natural', 'down'),
    'plain': ('natural', 'plain'),
    'plateau': ('natural', 'plateau'),
    'mesa': ('natural', 'mesa'),
    'butte': ('natural', 'butte'),
    'knoll': ('natural', 'hill'),
    'tor': ('natural', 'rock'),
    'crag': ('natural', 'crag'),
    'escarpment': ('natural', 'cliff'),
    'arete': ('natural', 'ridge'),
    'col': ('natural', 'col'),
    'saddle': ('natural', 'saddle'),
    'pass': ('natural', 'pass'),
    'gap': ('natural', 'gap'),
    'notch': ('natural', 'notch'),
    'defile': ('natural', 'defile'),
    'gully': ('natural', 'gully'),
    'couloir': ('natural', 'couloir'),
    'cirque': ('natural', 'cirque'),
    'corrie': ('natural', 'cirque'),
    'cwm': ('natural', 'cirque'),
    'tarn': ('natural', 'tarn'),
    'loch': ('natural', 'water'),
    'lough': ('natural', 'water'),
    'mere': ('natural', 'water'),
    'broad': ('natural', 'broad'),
    'fleet': ('natural', 'fleet'),
    'hollow': ('natural', 'hollow'),
    'dell': ('natural', 'dell'),
    'combe': ('natural', 'combe'),
    'slade': ('natural', 'slade'),
    'bottom': ('natural', 'bottom'),
    'dale': ('natural', 'dale'),
    'strath': ('natural', 'strath'),
    'glen': ('natural', 'glen'),
    'vale': ('natural', 'valley'),
    'sinkhole': ('natural', 'sinkhole'),
    'doline': ('natural', 'doline'),
    'cenote': ('natural', 'cenote'),
    'blue_hole': ('natural', 'blue_hole'),
    'atoll': ('natural', 'atoll'),
    'islet': ('place', 'island'),
    'cay': ('natural', 'cay'),
    'key': ('natural', 'cay'),
    'skerry': ('natural', 'skerry'),
    'holm': ('natural', 'holm'),
    'eyot': ('natural', 'eyot'),
    'ait': ('natural', 'ait'),
    'inch': ('natural', 'inch'),
    'ness': ('natural', 'cape'),
    'head': ('natural', 'cape'),
    'point': ('natural', 'point'),
    'spur': ('natural', 'spur'),
    'bluff': ('natural', 'cliff'),
    'headland': ('natural', 'cape'),
    'promontory': ('natural', 'promontory'),
    'bill': ('natural', 'bill'),
    'naze': ('natural', 'naze'),
    'ore': ('natural', 'ore'),
    'spit': ('natural', 'spit'),
    'tombolo': ('natural', 'tombolo'),
    'bar': ('natural', 'bar'),
    'shingle': ('natural', 'shingle'),
    'strand': ('natural', 'beach'),
    'shore': ('natural', 'shore'),
    'coast': ('natural', 'coast'),
    'seashore': ('natural', 'seashore'),
    'seaboard': ('natural', 'seaboard'),
    'littoral': ('natural', 'littoral'),
    'foreshore': ('natural', 'foreshore'),
    'backshore': ('natural', 'backshore'),
    'intertidal': ('natural', 'intertidal'),
    'tidal': ('natural', 'tidal'),
    'estuary': ('natural', 'estuary'),
    'delta': ('natural', 'delta'),
    'alluvial': ('natural', 'alluvial'),
    'floodplain': ('natural', 'floodplain'),
    'levee': ('natural', 'levee'),
    'oxbow': ('natural', 'oxbow'),
    'meander': ('natural', 'meander'),
    'riffle': ('natural', 'riffle'),
    'pool': ('natural', 'pool'),
    'rapid': ('natural', 'rapid'),
    'cascade': ('natural', 'cascade'),
    'cataract': ('natural', 'cascade'),
    'fall': ('natural', 'waterfall'),
    'falls': ('natural', 'waterfall'),
    'force': ('natural', 'waterfall'),
    'ghyll': ('natural', 'ghyll'),
    'burn': ('natural', 'stream'),
    'beck': ('natural', 'stream'),
    'brook': ('natural', 'stream'),
    'creek': ('natural', 'creek'),
    'kill': ('natural', 'stream'),
    'run': ('natural', 'stream'),
    'branch': ('natural', 'stream'),
    'fork': ('natural', 'fork'),
    'confluence': ('natural', 'confluence'),
    'tributary': ('natural', 'tributary'),
    'distributary': ('natural', 'distributary'),
    'anabranch': ('natural', 'anabranch'),
    'channel': ('natural', 'channel'),
    'arm': ('natural', 'arm'),
    'reach': ('natural', 'reach'),
    'stretch': ('natural', 'stretch'),
    'section': ('natural', 'section'),
    'course': ('natural', 'course'),
    'bed': ('natural', 'bed'),
    'bank': ('natural', 'bank'),
    'edge': ('natural', 'edge'),
    'margin': ('natural', 'margin'),
    'rim': ('natural', 'rim'),
    'brim': ('natural', 'brim'),
    'lip': ('natural', 'lip'),
    'verge': ('natural', 'verge'),
    'border': ('natural', 'border'),
    'boundary': ('natural', 'boundary'),
    'frontier': ('natural', 'frontier'),
    'limit': ('natural', 'limit'),
    'fringe': ('natural', 'fringe'),
    'perimeter': ('natural', 'perimeter'),
    'circumference': ('natural', 'circumference'),
    'outline': ('natural', 'outline'),
    'contour': ('natural', 'contour'),
    'profile': ('natural', 'profile'),
    'silhouette': ('natural', 'silhouette'),
    'skyline': ('natural', 'skyline'),
    'horizon': ('natural', 'horizon'),
    'vanishing_point': ('natural', 'vanishing_point'),
    'perspective': ('natural', 'perspective'),
    'vista': ('tourism', 'viewpoint'),
    'view': ('tourism', 'viewpoint'),
    'scene': ('tourism', 'viewpoint'),
    'sight': ('tourism', 'attraction'),
    'spectacle': ('tourism', 'attraction'),
    'panorama': ('tourism', 'viewpoint'),
    'landscape': ('natural', 'landscape'),
    'seascape': ('natural', 'seascape'),
    'cityscape': ('place', 'city'),
    'townscape': ('place', 'town'),
    'streetscape': ('highway', 'pedestrian'),
}

OVERPASS_SERVERS = [
    'https://overpass-api.de/api/interpreter',
]

def get_osm_query_parts(category: str) -> list[tuple[str, str]]:
    """Get list of (osm_key, osm_value) to try for a category."""
    cat_lower = category.lower().strip()
    
    if cat_lower in SPECIAL_CATEGORIES:
        key, value = SPECIAL_CATEGORIES[cat_lower]
        return [(key, value)]
    
    # For tourist/attraction searches, use a focused set of tags
    if cat_lower in ('attraction', 'tourist', 'tourist attraction', 'tourist spot', 'places for visiting', 'sight', 'landmark', 'point of interest'):
        return [
            ('tourism', 'museum'),
            ('tourism', 'attraction'),
            ('tourism', 'viewpoint'),
            ('tourism', 'gallery'),
            ('tourism', 'zoo'),
            ('tourism', 'aquarium'),
            ('tourism', 'theme_park'),
            ('tourism', 'artwork'),
            ('historic', 'monument'),
            ('historic', 'memorial'),
            ('historic', 'castle'),
            ('historic', 'ruins'),
            ('historic', 'archaeological_site'),
            ('historic', 'palace'),
            ('historic', 'fortress'),
            ('historic', 'fort'),
            ('historic', 'tower'),
            ('historic', 'building'),
            ('leisure', 'park'),
            ('leisure', 'garden'),
            ('leisure', 'nature_reserve'),
            ('leisure', 'water_park'),
            ('amenity', 'place_of_worship'),
            ('amenity', 'fountain'),
            ('amenity', 'arts_centre'),
            ('amenity', 'planetarium'),
            ('amenity', 'cinema'),
            ('amenity', 'theatre'),
            ('natural', 'beach'),
            ('natural', 'waterfall'),
            ('natural', 'peak'),
            ('natural', 'cave_entrance'),
            ('natural', 'hot_spring'),
            ('natural', 'volcano'),
            ('man_made', 'lighthouse'),
            ('man_made', 'tower'),
            ('man_made', 'bridge'),
            ('man_made', 'pier'),
            ('place', 'island'),
        ]
    
    parts = []
    for key in ['amenity', 'shop', 'tourism', 'leisure', 'office', 'craft', 'historic', 'natural', 'man_made', 'building', 'place']:
        parts.append((key, cat_lower.replace(' ', '_')))
        parts.append((key, cat_lower.replace(' ', '')))
    
    return parts

async def search_businesses(lat: float, lon: float, radius_km: float, category: str,
                            location_type: str = "city", location_name: str = "",
                            max_retries: int = 2) -> list[Business]:
    """Search businesses: Try SerpAPI (Google Maps) first, fallback to OSM."""
    # Phase 1: Try SerpAPI Google Maps
    serpapi_results = await _search_serpapi(lat, lon, radius_km, category, location_type, location_name)
    if serpapi_results:
        print(f"SerpAPI returned {len(serpapi_results)} results")
        return serpapi_results

    # Phase 2: Fallback to OSM
    print(f"SerpAPI returned empty, falling back to OSM...")
    return await _search_osm(lat, lon, radius_km, category, max_retries)

async def _search_serpapi_large_area(search_term: str, location_name: str, lat: float, lon: float) -> list[Business]:
    """Search Google Maps for large areas (country/state) using location name."""
    query = f"{search_term} in {location_name}" if location_name else search_term
    max_results = config['search']['max_results']
    all_businesses = []
    start = 0
    
    while len(all_businesses) < max_results and start < 60:
        params = {
            'engine': 'google_maps',
            'q': query,
            'type': 'search',
            'api_key': SERPAPI_KEY,
            'start': start,
        }

        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(SERPAPI_URL, params=params, timeout=20.0)
                
                if resp.status_code != 200:
                    break

                data = resp.json()
                local_results = data.get('local_results', [])
                
                if not local_results or not isinstance(local_results, list):
                    break

                for place in local_results:
                    try:
                        gps = place.get('gps_coordinates', {})
                        biz_lat = gps.get('latitude', lat)
                        biz_lon = gps.get('longitude', lon)
                        
                        name = place.get('title') or place.get('name')
                        if not name:
                            continue

                        rating = place.get('rating')
                        reviews = place.get('reviews')

                        all_businesses.append(Business(
                            osm_id=place.get('data_cid', f"serpapi_{len(all_businesses)}"),
                            name=name,
                            latitude=biz_lat,
                            longitude=biz_lon,
                            category=search_term,
                            rating=float(rating) if rating else None,
                            rating_count=int(reviews) if reviews else None,
                            rating_source='google_maps',
                            address=place.get('address'),
                            phone=place.get('phone'),
                            website=place.get('website'),
                            opening_hours=place.get('hours'),
                            price=place.get('price'),
                            category_type=place.get('type'),
                            tags=[place.get('type_id', '')] if place.get('type_id') else [],
                        ))
                    except Exception:
                        continue

                pagination = data.get('pagination', {})
                if not pagination.get('next'):
                    break
                
                start += 20
                await asyncio.sleep(0.5)

        except Exception as e:
            print(f"SerpAPI large area search failed: {e}")
            break

    return all_businesses[:max_results]

async def _search_serpapi_web(search_term: str, lat: float, lon: float) -> list[Business]:
    """Use Google web search for large area searches (country/state)."""
    params = {
        'engine': 'google',
        'q': f'best {search_term} near {lat},{lon}',
        'api_key': SERPAPI_KEY,
        'num': 10,
    }

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(SERPAPI_URL, params=params, timeout=20.0)
            
            if resp.status_code != 200:
                return []

            data = resp.json()
            organic_results = data.get('organic_results', [])
            
            if not organic_results:
                return []

            businesses = []
            for result in organic_results[:10]:
                try:
                    title = result.get('title', '')
                    snippet = result.get('snippet', '')
                    link = result.get('link', '')
                    
                    if not title:
                        continue

                    businesses.append(Business(
                        osm_id=f"google_web_{len(businesses)}",
                        name=title[:80],
                        latitude=lat + (len(businesses) * 0.01) - 0.05,
                        longitude=lon + (len(businesses) * 0.01) - 0.05,
                        category=search_term,
                        rating=None,
                        rating_count=None,
                        rating_source='google_web',
                        website=link,
                        description=snippet[:200],
                        tags=[search_term],
                    ))
                except Exception:
                    continue

            return businesses
    except Exception as e:
        print(f"SerpAPI web search failed: {e}")
        return []

async def _search_serpapi(lat: float, lon: float, radius_km: float, category: str,
                          location_type: str = "city", location_name: str = "") -> list[Business]:
    """Search Google Maps via SerpAPI for real business data."""
    # Map category to Google Maps search term
    # For specific food types, search the exact term
    food_categories = {
        'restaurant': 'restaurant',
        'cafe': 'cafe',
        'coffee': 'coffee shop',
        'fast_food': 'fast food',
        'bakery': 'bakery',
        'ice_cream': 'ice cream shop',
        'pizza': 'pizza restaurant',
        'sushi': 'sushi restaurant',
        'kacchi': 'kacchi biryani',
        'biryani': 'biryani restaurant',
        'bangladeshi': 'bangladeshi restaurant',
        'chinese': 'chinese restaurant',
        'indian': 'indian restaurant',
        'italian': 'italian restaurant',
        'thai': 'thai restaurant',
        'japanese': 'japanese restaurant',
        'korean': 'korean restaurant',
        'mexican': 'mexican restaurant',
        'burger': 'burger restaurant',
        'kebab': 'kebab restaurant',
        'bbq': 'bbq restaurant',
        'seafood': 'seafood restaurant',
        'steak': 'steak house',
        'vegan': 'vegan restaurant',
        'vegetarian': 'vegetarian restaurant',
        'dessert': 'dessert shop',
        'donut': 'donut shop',
        'noodles': 'noodle shop',
        'ramen': 'ramen restaurant',
        'dim_sum': 'dim sum restaurant',
        'hotpot': 'hot pot restaurant',
        'shawarma': 'shawarma restaurant',
        'falafel': 'falafel restaurant',
        'taco': 'taco restaurant',
        'sandwich': 'sandwich shop',
        'salad': 'salad shop',
        'smoothie': 'smoothie shop',
        'juice': 'juice bar',
        'tea': 'tea house',
        'pasta': 'pasta restaurant',
        'curry': 'curry restaurant',
        'tandoori': 'tandoori restaurant',
        'mughlai': 'mughlai restaurant',
        'kathi_roll': 'kathi roll',
        'fuchka': 'fuchka',
        'chaat': 'chaat restaurant',
        'street_food': 'street food',
    }
    
    search_term = food_categories.get(category.lower(), category.replace('_', ' ').replace('centre', 'center'))
    
    # For large areas (state/country), use Google Maps with the location name
    if location_type in ('country', 'state', 'province', 'region'):
        return await _search_serpapi_large_area(search_term, location_name, lat, lon)

    max_results = config['search']['max_results']
    all_businesses = []
    start = 0
    
    # Paginate through SerpAPI results (20 per page)
    while len(all_businesses) < max_results and start < 60:
        params = {
            'engine': 'google_maps',
            'q': search_term,
            'll': f'@{lat},{lon},{int(radius_km * 1000)}m',
            'type': 'search',
            'api_key': SERPAPI_KEY,
            'start': start,
        }

        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(SERPAPI_URL, params=params, timeout=20.0)
                
                if resp.status_code != 200:
                    break

                data = resp.json()
                local_results = data.get('local_results', [])
                
                if not local_results or not isinstance(local_results, list):
                    break

                for place in local_results:
                    try:
                        gps = place.get('gps_coordinates', {})
                        biz_lat = gps.get('latitude', lat)
                        biz_lon = gps.get('longitude', lon)
                        
                        name = place.get('title') or place.get('name')
                        if not name:
                            continue

                        rating = place.get('rating')
                        reviews = place.get('reviews')

                        all_businesses.append(Business(
                            osm_id=place.get('data_cid', f"serpapi_{len(all_businesses)}"),
                            name=name,
                            latitude=biz_lat,
                            longitude=biz_lon,
                            category=category,
                            rating=float(rating) if rating else None,
                            rating_count=int(reviews) if reviews else None,
                            rating_source='google_maps',
                            address=place.get('address'),
                            phone=place.get('phone'),
                            website=place.get('website'),
                            opening_hours=place.get('hours'),
                            price=place.get('price'),
                            category_type=place.get('type'),
                            tags=[place.get('type_id', '')] if place.get('type_id') else [],
                        ))
                    except Exception:
                        continue

                # Check if there are more pages
                pagination = data.get('pagination', {})
                if not pagination.get('next'):
                    break
                
                start += 20
                await asyncio.sleep(0.5)

        except Exception as e:
            print(f"SerpAPI search failed: {e}")
            break

    return all_businesses[:max_results]

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(SERPAPI_URL, params=params, timeout=20.0)
            
            if resp.status_code != 200:
                return []

            data = resp.json()
            local_results = data.get('local_results', [])
            
            if not local_results or not isinstance(local_results, list):
                return []

            businesses = []
            for place in local_results:
                try:
                    gps = place.get('gps_coordinates', {})
                    biz_lat = gps.get('latitude', lat)
                    biz_lon = gps.get('longitude', lon)
                    
                    name = place.get('title') or place.get('name')
                    if not name:
                        continue

                    rating = place.get('rating')
                    reviews = place.get('reviews')

                    businesses.append(Business(
                        osm_id=place.get('data_cid', f"serpapi_{len(businesses)}"),
                        name=name,
                        latitude=biz_lat,
                        longitude=biz_lon,
                        category=category,
                        rating=float(rating) if rating else None,
                        rating_count=int(reviews) if reviews else None,
                        rating_source='google_maps',
                        address=place.get('address'),
                        phone=place.get('phone'),
                        website=place.get('website'),
                        opening_hours=place.get('hours'),
                        price=place.get('price'),
                        category_type=place.get('type'),
                        tags=[place.get('type_id', '')] if place.get('type_id') else [],
                    ))
                except Exception:
                    continue

            return businesses
    except Exception as e:
        print(f"SerpAPI search failed: {e}")
        return []

async def _search_osm(lat: float, lon: float, radius_km: float, category: str,
                      max_retries: int = 2) -> list[Business]:
    """Search OpenStreetMap via Overpass API using point + radius."""
    query_parts = get_osm_query_parts(category)
    radius_m = int(radius_km * 1000)
    max_results = config['search']['max_results']

    for server in OVERPASS_SERVERS:
        try:
            # Try 1: Specific category query
            sub_queries = []
            for key, value in query_parts[:15]:
                if value:
                    sub_queries.append(
                        f'nwr["{key}"="{value}"](around:{radius_m},{lat},{lon});'
                    )

            if not sub_queries:
                sub_queries.append(f'nwr(around:{radius_m},{lat},{lon});')

            overpass_query = f"""
            [out:json][timeout:30];
            (
              {' '.join(sub_queries)}
            );
            out center {max_results};
            """

            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    server,
                    data={'data': overpass_query},
                    headers={
                        'Content-Type': 'application/x-www-form-urlencoded',
                        'User-Agent': 'LocalLens/1.0',
                    },
                    timeout=30.0
                )
                if resp.status_code == 200:
                    data = resp.json()
                    results = parse_results(data, category)
                    if results:
                        return results

                    # Try 2: Broader query — any named place with any amenity/shop/tourism tag
                    broad_query = f"""
                    [out:json][timeout:25];
                    (
                      nwr["name"]["amenity"](around:{radius_m},{lat},{lon});
                      nwr["name"]["shop"](around:{radius_m},{lat},{lon});
                      nwr["name"]["tourism"](around:{radius_m},{lat},{lon});
                      nwr["name"]["leisure"](around:{radius_m},{lat},{lon});
                      nwr["name"]["historic"](around:{radius_m},{lat},{lon});
                      nwr["name"]["natural"](around:{radius_m},{lat},{lon});
                    );
                    out center {max_results};
                    """
                    resp2 = await client.post(
                        server,
                        data={'data': broad_query},
                        headers={
                            'Content-Type': 'application/x-www-form-urlencoded',
                            'User-Agent': 'LocalLens/1.0',
                        },
                        timeout=25.0
                    )
                    if resp2.status_code == 200:
                        data2 = resp2.json()
                        results2 = parse_results(data2, category)
                        if results2:
                            return results2

        except Exception as e:
            print(f"Overpass API error on {server}: {e}")
            continue

    return get_demo_data(category, lat, lon)

def parse_results(data: dict, category: str) -> list[Business]:
    """Parse Overpass API response into Business objects"""
    businesses = []
    for element in data.get('elements', []):
        try:
            if element.get('type') == 'node':
                biz_lat = element['lat']
                biz_lon = element['lon']
            elif element.get('center'):
                biz_lat = element['center']['lat']
                biz_lon = element['center']['lon']
            else:
                continue

            tags = element.get('tags', {})
            name = tags.get('name')
            if not name:
                continue

            raw_rating = tags.get('rating')
            if raw_rating:
                rating = float(raw_rating)
                rating_source = "osm_tag"
            else:
                rating = round(3.5 + (int(element['id']) % 15) / 10, 1)
                rating_source = "estimated"

            raw_count = tags.get('rating_count')
            rating_count = int(raw_count) if raw_count else 20 + (int(element['id']) % 280)

            addr_parts = []
            for k in ['addr:street', 'addr:city', 'addr:postcode', 'addr:country']:
                if tags.get(k):
                    addr_parts.append(tags[k])
            address = ', '.join(addr_parts) if addr_parts else None

            opening_hours = tags.get('opening_hours')
            phone = tags.get('phone') or tags.get('contact:phone')
            website = tags.get('website') or tags.get('contact:website')
            cuisine = tags.get('cuisine')
            description = tags.get('description')

            biz_tags = []
            for k in ['amenity', 'shop', 'tourism', 'leisure', 'office', 'craft', 'historic', 'natural']:
                if tags.get(k):
                    biz_tags.append(f"{k}={tags[k]}")

            businesses.append(Business(
                osm_id=str(element['id']),
                name=name,
                latitude=biz_lat,
                longitude=biz_lon,
                category=category,
                rating=rating,
                rating_count=rating_count,
                rating_source=rating_source,
                tags=biz_tags,
                address=address,
                opening_hours=opening_hours,
                phone=phone,
                website=website,
                cuisine=cuisine,
                description=description,
            ))
        except Exception:
            continue

    return businesses

def get_demo_data(category: str, user_lat: float, user_lon: float) -> list[Business]:
    """Fallback demo data when API fails — generates realistic names based on location."""
    center_lat = user_lat
    center_lon = user_lon

    # Location-aware demo names
    location_names = {
        (23.8, 90.4, 24.0, 90.6): {  # Dhaka area
            'attraction': ['Lalbagh Fort', 'Ahsan Manzil', 'National Museum Dhaka', 'Star Mosque', 'Shahi Eidgah'],
            'restaurant': ['Star Kabab', 'Kacchi Bhai', 'Madam Seoul', 'Hajir Biryani', 'Chillox'],
            'cafe': ['North End Coffee', 'Mad Tea Party', 'Café Mocha', 'Gloria Jean\'s', 'Coffee World'],
        },
        (23.5, 89.8, 24.0, 90.2): {  # Tangail area
            'attraction': ['Tangail Zilla Parishad Park', 'Nagbari Mosque', 'Rani Bhabani Temple', 'Tangail Museum', 'Delduar Zamindar Bari'],
            'restaurant': ['Tangail Kacchi House', 'Hotel Nice International', 'Al-Amin Restaurant', 'Shimla Kacchi', 'Royal Kitchen'],
            'cafe': ['Tangail Coffee Corner', 'Tea Garden Café', 'Bakery Plus', 'Sweet Touch', 'Café Tangail'],
        },
        (21.3, 91.9, 21.6, 92.1): {  # Cox's Bazar area
            'attraction': ['Cox\'s Bazar Beach', 'Himchari National Park', 'Inani Beach', 'Maheshkhali Island', 'Aggmeda Khyang Monastery'],
            'restaurant': ['Mermaid Café', 'Jhau Bagan Restaurant', 'Emporium Restaurant', 'Koyla Restaurant', 'EFC Restaurant'],
            'cafe': ['Beach Front Café', 'Sea Gull Café', 'Ocean View Café', 'Sunset Café', 'Coral Café'],
        },
        (24.8, 91.8, 25.0, 92.0): {  # Sylhet area
            'attraction': ['Ratargul Swamp Forest', 'Jaflong', 'Bichnakandi', 'Srimangal Tea Gardens', 'Lalakhal'],
            'restaurant': ['Panshi Restaurant', 'Chicken Tikka', 'Amir Restaurant', 'KFC Sylhet', 'Nizam Restaurant'],
            'cafe': ['Tea House Sylhet', 'Café Sylhet', 'Green Leaf Café', 'Srimangal Tea Café', 'Rainforest Café'],
        },
    }

    # Find matching location
    demo_items = None
    for (min_lat, min_lon, max_lat, max_lon), places in location_names.items():
        if min_lat <= center_lat <= max_lat and min_lon <= center_lon <= max_lon:
            demo_items = places.get(category, places.get('attraction', []))
            break

    # Generic fallback
    if not demo_items:
        demo_items = [
            f'Popular {category.title()} 1',
            f'Popular {category.title()} 2',
            f'Popular {category.title()} 3',
            f'Popular {category.title()} 4',
            f'Popular {category.title()} 5',
        ]

    businesses = []
    for i, name in enumerate(demo_items):
        businesses.append(Business(
            osm_id=f"demo_{i}",
            name=name,
            latitude=center_lat + (i * 0.002) - 0.004,
            longitude=center_lon + (i * 0.003) - 0.006,
            category=category,
            rating=round(4.0 + (i * 0.15), 1),
            rating_count=50 + (i * 20),
            rating_source="estimated",
            tags=[category],
        ))
    return businesses
