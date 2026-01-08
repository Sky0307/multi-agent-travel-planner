"""Mock Search API Tool for Travel Information"""
import json
import os
from typing import List, Dict, Any
from .access_control import ToolAccessControl


# Load sample data once at module import
DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'data', 'sample_data.json')

def load_sample_data() -> Dict[str, Any]:
    """Load travel data from JSON file"""
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


# Cache the data
TRAVEL_DATA = load_sample_data()


@ToolAccessControl(
    tool_name="search_tool",
    allowed_agents=["destination_researcher", "travel_coordinator"]
)
def search_attractions(destination: str, preferences: List[str] = None) -> List[Dict[str, Any]]:
    """
    Search for attractions at a destination.

    Args:
        destination: Name of the destination (e.g., "Paris", "Tokyo")
        preferences: Optional list of preferred activity types

    Returns:
        List of top attractions with details (name, type, rating, hours, cost)

    Raises:
        PermissionError: If agent doesn't have access to this tool
        ValueError: If destination not found
    """
    # Check if destination exists
    if destination not in TRAVEL_DATA:
        available = list(TRAVEL_DATA.keys())
        raise ValueError(
            f"Destination '{destination}' not found. "
            f"Available destinations: {', '.join(available)}"
        )

    attractions = TRAVEL_DATA[destination]['attractions']

    # Filter by preferences if provided
    if preferences:
        # Convert preferences to lowercase for case-insensitive matching
        prefs_lower = [p.lower() for p in preferences]
        filtered = [
            attr for attr in attractions
            if any(pref in attr['type'].lower() for pref in prefs_lower)
        ]
        # If filters produce results, use them; otherwise return all
        attractions = filtered if filtered else attractions

    # Return top 5 attractions sorted by rating
    sorted_attractions = sorted(attractions, key=lambda x: x['rating'], reverse=True)
    return sorted_attractions[:5]


@ToolAccessControl(
    tool_name="search_tool",
    allowed_agents=["destination_researcher", "travel_coordinator"]
)
def get_destination_info(destination: str) -> Dict[str, Any]:
    """
    Get general information about a destination.

    Args:
        destination: Name of the destination

    Returns:
        Dictionary with hotel prices, meal costs, season info, flight costs

    Raises:
        PermissionError: If agent doesn't have access to this tool
        ValueError: If destination not found
    """
    if destination not in TRAVEL_DATA:
        available = list(TRAVEL_DATA.keys())
        raise ValueError(
            f"Destination '{destination}' not found. "
            f"Available destinations: {', '.join(available)}"
        )

    data = TRAVEL_DATA[destination]
    return {
        'hotels': data['hotels'],
        'avg_meal_cost': data['avg_meal_cost'],
        'season_info': data['season_info'],
        'avg_flight_cost': data['avg_flight_cost']
    }


def get_available_destinations() -> List[str]:
    """
    Get list of all available destinations.
    No access control - public information.

    Returns:
        List of destination names
    """
    return list(TRAVEL_DATA.keys())