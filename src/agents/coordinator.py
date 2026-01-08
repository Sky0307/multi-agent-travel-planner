"""Travel Coordinator Agent - Orchestrates the travel planning process"""
from typing import Dict, Any, Optional
from .utils import call_llm, parse_json_response

# Agent configuration
AGENT_ID = "travel_coordinator"
MAX_TOKENS = 400

# Ultra-optimized system prompt (< 150 tokens)
SYSTEM_PROMPT = """You are a travel coordinator. Parse travel requests and extract key details.
Extract: destination, start_date, end_date, budget (USD), travelers (number), preferences (list).
If budget or travelers not specified, set to null.
Return ONLY valid JSON with these exact keys. Be concise."""


def parse_travel_request(user_request: str) -> Dict[str, Any]:
    """
    Parse user's travel request and extract structured information.

    Args:
        user_request: Natural language travel request from user

    Returns:
        Dictionary with parsed travel details or error
    """
    # Create user message
    user_message = f"""Parse this travel request into JSON:

Request: "{user_request}"

Return JSON with: destination, start_date, end_date, budget, travelers, preferences
Example: {{"destination": "Paris", "start_date": "2024-06-01", "end_date": "2024-06-07", "budget": 2000, "travelers": 2, "preferences": ["culture", "food"]}}"""

    # Call LLM
    result = call_llm(
        system_prompt=SYSTEM_PROMPT,
        user_message=user_message,
        agent_id=AGENT_ID,
        max_tokens=MAX_TOKENS
    )

    if not result["success"]:
        return {
            "success": False,
            "error": result.get("error", "LLM call failed"),
            "data": None
        }

    # Parse JSON response
    parsed_data = parse_json_response(result["response"])

    if parsed_data is None:
        # Fallback: return raw response with error
        return {
            "success": False,
            "error": "Failed to parse JSON from response",
            "raw_response": result["response"],
            "data": None
        }

    # Validate required fields (destination and dates are strictly required)
    required_fields = ["destination", "start_date", "end_date"]
    missing_fields = [f for f in required_fields if f not in parsed_data]

    if missing_fields:
        return {
            "success": False,
            "error": f"Missing required fields: {', '.join(missing_fields)}",
            "data": parsed_data
        }

    # Apply defaults for optional fields with user notification
    defaults_applied = []

    if "budget" not in parsed_data or parsed_data.get("budget") is None or parsed_data.get("budget") == "":
        parsed_data["budget"] = 500
        defaults_applied.append("budget ($500)")

    if "travelers" not in parsed_data or parsed_data.get("travelers") is None or parsed_data.get("travelers") == "":
        parsed_data["travelers"] = 1
        defaults_applied.append("travelers (1)")

    # Add preferences if missing
    if "preferences" not in parsed_data:
        parsed_data["preferences"] = []

    # Prepare response
    response = {
        "success": True,
        "data": parsed_data,
        "tokens": result["total_tokens"],
        "cost": result["cost"]
    }

    # Add notification about defaults if any were applied
    if defaults_applied:
        response["defaults_applied"] = defaults_applied

    return response


def compile_final_itinerary(
    user_input: Dict[str, Any],
    budget_breakdown: Dict[str, float],
    attractions: list,
    destination_info: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Compile all information into a final travel itinerary.

    Args:
        user_input: Parsed user requirements
        budget_breakdown: Budget allocation
        attractions: List of recommended attractions
        destination_info: Destination details

    Returns:
        Final itinerary with summary and recommendations
    """
    # Create compilation prompt
    user_message = f"""Create a concise travel itinerary summary in JSON format.

Destination: {user_input['destination']}
Dates: {user_input['start_date']} to {user_input['end_date']}
Budget: ${budget_breakdown['total']}
Travelers: {user_input['travelers']}

Budget Breakdown:
- Accommodation: ${budget_breakdown['accommodation']}
- Food: ${budget_breakdown['food']}
- Activities: ${budget_breakdown['activities']}
- Transport: ${budget_breakdown['transport']}

Top Attractions: {', '.join([a['name'] for a in attractions[:5]])}

Return JSON with:
- summary: brief trip overview (1-2 sentences)
- recommendations: list of 3-5 key tips
- daily_activities: suggested activities per day

Keep it concise and practical."""

    result = call_llm(
        system_prompt="You are a travel planner. Create concise itinerary summaries in JSON format only.",
        user_message=user_message,
        agent_id=AGENT_ID,
        max_tokens=MAX_TOKENS
    )

    if not result["success"]:
        # Return basic itinerary
        return {
            "success": False,
            "summary": f"Trip to {user_input['destination']} for {user_input['travelers']} travelers",
            "recommendations": ["Book accommodations early", "Try local cuisine", "Check weather forecast"],
            "error": result.get("error")
        }

    parsed = parse_json_response(result["response"])

    if parsed:
        return {
            "success": True,
            "data": parsed,
            "tokens": result["total_tokens"],
            "cost": result["cost"]
        }
    else:
        # Fallback itinerary
        return {
            "success": False,
            "summary": f"Trip to {user_input['destination']} for {user_input['travelers']} travelers",
            "recommendations": ["Book early", "Try local food", "Visit top attractions"],
            "error": "Failed to parse itinerary JSON"
        }