"""Module B: Location Resolver - Convert location to coordinates"""
import httpx
import re
import yaml

with open('config/settings.yaml') as f:
    config = yaml.safe_load(f)

LOCATION_TYPE_RADII = {
    'neighbourhood': 3,
    'suburb': 5,
    'quarter': 5,
    'city_district': 8,
    'town': 10,
    'city': 15,
    'county': 20,
    'district': 30,
    'state': 50,
    'province': 50,
    'region': 50,
    'country': 100,
}

async def resolve_location(query: str, search_mode: str = "near") -> dict:
    """Resolve location from user query.
    
    Auto-detects location type (neighbourhood, city, district, country)
    and sets appropriate search radius.
    """
    
    # Check if it's coordinates (lat,lon format)
    coord_match = re.match(r'(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)', query)
    if coord_match:
        lat = float(coord_match.group(1))
        lon = float(coord_match.group(2))
        radius = config['location']['default_radius_km']
        radius_match = re.search(r'(\d+)\s*km', query, re.IGNORECASE)
        if radius_match:
            radius = min(float(radius_match.group(1)), config['location']['max_radius_km'])
        return {
            'mode': 'near',
            'lat': lat,
            'lon': lon,
            'radius_km': radius,
            'place_name': f'{lat}, {lon}',
        }

    # Check for explicit radius in query
    user_radius = None
    radius_match = re.search(r'(\d+)\s*km', query, re.IGNORECASE)
    if radius_match:
        user_radius = min(float(radius_match.group(1)), config['location']['max_radius_km'])

    # Check for "near me" or empty - use IP geolocation
    if not query or 'near me' in query.lower() or 'nearby' in query.lower() or query.lower().strip() == 'here':
        loc = await get_user_location()
        loc['radius_km'] = user_radius or config['location']['default_radius_km']
        return loc

    location = query.strip()

    # Geocode and detect location type
    return await geocode_with_type(location, user_radius)

async def geocode_with_type(place: str, user_radius: float = None) -> dict:
    """Geocode a place, detect its type, and set appropriate radius."""
    url = "https://nominatim.openstreetmap.org/search"
    params = {'q': place, 'format': 'json', 'limit': 1, 'addressdetails': 1}
    headers = {'User-Agent': 'LocalLens/1.0'}

    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params, headers=headers, timeout=10.0)
        data = resp.json()

        if data:
            result = data[0]
            address = result.get('address', {})
            display_name = result.get('display_name', place)

            # Detect location type from OSM type or address keys
            osm_type = result.get('type', '')
            osm_class = result.get('class', '')
            
            # Determine the most specific location type
            loc_type = _detect_location_type(osm_type, osm_class, address)
            
            # Set radius based on location type (override if user specified)
            if user_radius:
                radius = user_radius
            else:
                radius = LOCATION_TYPE_RADII.get(loc_type, 30)

            return {
                'mode': 'near',
                'lat': float(result['lat']),
                'lon': float(result['lon']),
                'radius_km': radius,
                'place_name': display_name,
                'location_type': loc_type,
            }

    # Default fallback
    return {
        'mode': 'near',
        'lat': 40.7128,
        'lon': -74.0060,
        'radius_km': user_radius or 30,
        'place_name': 'New York City (default)',
        'location_type': 'city',
    }

def _detect_location_type(osm_type: str, osm_class: str, address: dict) -> str:
    """Detect the most relevant location type from OSM data."""
    # Check address dict for specific type markers
    if address.get('neighbourhood') or address.get('quarter'):
        return 'neighbourhood'
    if address.get('suburb'):
        return 'suburb'
    if address.get('city_district'):
        return 'city_district'
    if address.get('town'):
        return 'town'
    if address.get('city'):
        return 'city'
    if address.get('county'):
        return 'county'
    if address.get('state_district'):
        return 'district'
    if address.get('state'):
        return 'state'
    if address.get('country'):
        return 'country'

    # Fallback to OSM type/class
    type_map = {
        'neighbourhood': 'neighbourhood',
        'suburb': 'suburb',
        'quarter': 'quarter',
        'city_district': 'city_district',
        'town': 'town',
        'city': 'city',
        'county': 'county',
        'state_district': 'district',
        'state': 'state',
        'province': 'province',
        'country': 'country',
    }
    
    if osm_type in type_map:
        return type_map[osm_type]
    if osm_class in type_map:
        return type_map[osm_class]

    return 'city'  # Default

async def get_user_location() -> dict:
    """Get user location from IP"""
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get("http://ip-api.com/json/?fields=lat,lon", timeout=5.0)
            data = resp.json()
            return {
                'mode': 'near',
                'lat': data['lat'],
                'lon': data['lon'],
                'place_name': 'Your location',
                'location_type': 'near_me',
            }
    except:
        return {
            'mode': 'near',
            'lat': 40.7128,
            'lon': -74.0060,
            'place_name': 'New York City (default)',
            'location_type': 'city',
        }
