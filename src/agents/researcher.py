"""Destination Researcher Agent - Researches attractions and destination information"""
from typing import Dict, Any, List
from .utils import call_llm, parse_json_response
from ..tools.search_tool import (
    search_attractions,
    get_destination_info,
    get_available_destinations
)

# Agent configuration
AGENT_ID = "destination_researcher"
MAX_TOKENS = 350

# Ultra-optimized system prompt (< 120 tokens)
SYSTEM_PROMPT = """You are a destination researcher.
Suggest top attractions based on preferences and ratings.
Provide brief, practical descriptions (1 sentence each).
Return JSON with attractions list: [{name, description, priority}]
Keep descriptions under 20 words each."""


def research_destination(
    destination: str,
    preferences: List[str] = None,
    budget_tier: str = "mid"
) -> Dict[str, Any]:
    """
    Research destination and find top attractions.

    Args:
        destination: Destination name
        preferences: List of preference keywords (e.g., ["culture", "food"])
        budget_tier: Budget level (budget/mid/luxury)

    Returns:
        Dictionary with attractions and destination info
    """
    try:
        # Get attractions using search tool
        attractions = search_attractions(AGENT_ID, destination, preferences)

        # Get destination info
        dest_info = get_destination_info(AGENT_ID, destination)

        # Filter attractions by budget tier
        if budget_tier == "budget":
            # Prioritize free and low-cost attractions
            attractions = sorted(attractions, key=lambda x: (x['cost_usd'], -x['rating']))[:5]
        elif budget_tier == "luxury":
            # Include premium experiences
            attractions = sorted(attractions, key=lambda x: -x['rating'])[:5]
        else:
            # Balanced selection
            attractions = sorted(attractions, key=lambda x: (-x['rating'], x['cost_usd']))[:5]

        return {
            "success": True,
            "attractions": attractions,
            "destination_info": dest_info,
            "error": None
        }

    except ValueError as e:
        # Destination not found
        available = get_available_destinations()
        return {
            "success": False,
            "error": str(e),
            "available_destinations": available,
            "attractions": [],
            "destination_info": None
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Research failed: {str(e)}",
            "attractions": [],
            "destination_info": None
        }


def enhance_attractions_with_descriptions(
    attractions: List[Dict[str, Any]],
    preferences: List[str]
) -> Dict[str, Any]:
    """
    Use LLM to add engaging descriptions to attractions.

    Args:
        attractions: List of attraction dictionaries
        preferences: User preferences

    Returns:
        Enhanced attractions with AI-generated descriptions
    """
    if not attractions:
        return {
            "success": False,
            "enhanced_attractions": [],
            "error": "No attractions to enhance"
        }

    # Create compact attraction list for prompt
    attraction_names = [
        f"{a['name']} ({a['type']}, {a['rating']}★, ${a['cost_usd']})"
        for a in attractions
    ]

    user_message = f"""Create brief, engaging descriptions for these attractions.

Attractions:
{chr(10).join(f'{i+1}. {name}' for i, name in enumerate(attraction_names))}

User preferences: {', '.join(preferences) if preferences else 'general tourism'}

Return JSON: [{{"name": "attraction", "description": "1 sentence", "priority": "high/medium/low"}}]
Match priority to user preferences. Keep each description under 20 words."""

    result = call_llm(
        system_prompt=SYSTEM_PROMPT,
        user_message=user_message,
        agent_id=AGENT_ID,
        max_tokens=MAX_TOKENS
    )

    if not result["success"]:
        # Return attractions without enhanced descriptions
        return {
            "success": False,
            "enhanced_attractions": attractions,
            "error": "Failed to enhance descriptions",
            "tokens": 0,
            "cost": 0.0
        }

    parsed = parse_json_response(result["response"])

    if parsed and isinstance(parsed, list):
        # Merge AI descriptions with original data
        enhanced = []
        for i, attr in enumerate(attractions):
            enhanced_attr = attr.copy()
            if i < len(parsed):
                enhanced_attr["description"] = parsed[i].get("description", "Great attraction to visit")
                enhanced_attr["priority"] = parsed[i].get("priority", "medium")
            else:
                enhanced_attr["description"] = "Highly rated attraction"
                enhanced_attr["priority"] = "medium"
            enhanced.append(enhanced_attr)

        return {
            "success": True,
            "enhanced_attractions": enhanced,
            "tokens": result["total_tokens"],
            "cost": result["cost"]
        }
    else:
        # Fallback: add basic descriptions
        for attr in attractions:
            attr["description"] = f"Popular {attr['type']} with {attr['rating']}★ rating"
            attr["priority"] = "medium"

        return {
            "success": False,
            "enhanced_attractions": attractions,
            "error": "Failed to parse enhanced descriptions",
            "tokens": result.get("total_tokens", 0),
            "cost": result.get("cost", 0.0)
        }


def get_local_insights(destination: str, season_info: str) -> Dict[str, Any]:
    """
    Get local tips and insights for the destination.

    Args:
        destination: Destination name
        season_info: Season/weather information

    Returns:
        Local insights and tips
    """
    user_message = f"""Provide 3-4 practical local tips for visiting {destination}.

Season info: {season_info}

Return JSON: {{"tips": ["tip1", "tip2", "tip3"]}}
Focus on practical advice (weather, customs, safety, local etiquette).
Each tip should be 1 short sentence (under 15 words)."""

    result = call_llm(
        system_prompt="You are a travel expert. Provide concise local tips in JSON format only.",
        user_message=user_message,
        agent_id=AGENT_ID,
        max_tokens=200
    )

    if result["success"]:
        parsed = parse_json_response(result["response"])
        if parsed and "tips" in parsed:
            return {
                "success": True,
                "tips": parsed["tips"],
                "tokens": result["total_tokens"],
                "cost": result["cost"]
            }

    # Fallback tips
    return {
        "success": False,
        "tips": [
            "Check local weather forecast before packing",
            "Learn basic local phrases",
            "Respect local customs and dress codes",
            "Keep emergency contacts handy"
        ],
        "tokens": 0,
        "cost": 0.0
    }