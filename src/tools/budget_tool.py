"""Budget Calculator Tool for Travel Planning"""
from typing import Dict
from .access_control import ToolAccessControl


@ToolAccessControl(
    tool_name="budget_calculator",
    allowed_agents=["budget_analyst", "travel_coordinator"]
)
def calculate_budget_breakdown(total_budget: float) -> Dict[str, float]:
    """
    Calculate budget allocation breakdown.

    Breakdown percentages:
    - Accommodation: 35%
    - Food: 25%
    - Activities: 25%
    - Transport: 15%

    Args:
        total_budget: Total available budget in USD

    Returns:
        Dictionary with budget breakdown by category

    Raises:
        PermissionError: If agent doesn't have access to this tool
        ValueError: If budget is invalid
    """
    if total_budget <= 0:
        raise ValueError(f"Budget must be positive, got: ${total_budget}")

    return {
        "total": total_budget,
        "accommodation": round(total_budget * 0.35, 2),
        "food": round(total_budget * 0.25, 2),
        "activities": round(total_budget * 0.25, 2),
        "transport": round(total_budget * 0.15, 2),
        "remaining": 0.0  # Initially no spending
    }


@ToolAccessControl(
    tool_name="budget_calculator",
    allowed_agents=["budget_analyst", "travel_coordinator"]
)
def estimate_trip_cost(
    destination_info: Dict,
    num_nights: int,
    num_travelers: int,
    hotel_tier: str = "mid",
    meal_tier: str = "mid",
    num_activities: int = 5
) -> Dict[str, float]:
    """
    Estimate total trip cost based on destination and preferences.

    Args:
        destination_info: Destination data from search_tool
        num_nights: Number of nights staying
        num_travelers: Number of travelers
        hotel_tier: Hotel tier (budget/mid/luxury)
        meal_tier: Meal tier (budget/mid/luxury)
        num_activities: Estimated number of paid activities

    Returns:
        Dictionary with cost estimates

    Raises:
        PermissionError: If agent doesn't have access to this tool
    """
    # Get prices from destination info
    hotel_price = destination_info['hotels'].get(hotel_tier, destination_info['hotels']['mid'])['price_per_night']
    meal_price = destination_info['avg_meal_cost'].get(meal_tier, destination_info['avg_meal_cost']['mid'])
    flight_price = destination_info['avg_flight_cost']

    # Calculate estimates
    accommodation_cost = hotel_price * num_nights
    # 3 meals per day
    food_cost = meal_price * 3 * (num_nights + 1) * num_travelers
    # Average activity cost estimate (rough)
    activities_cost = num_activities * 25  # $25 average per activity
    transport_cost = flight_price * num_travelers

    total_cost = accommodation_cost + food_cost + activities_cost + transport_cost

    return {
        "accommodation": round(accommodation_cost, 2),
        "food": round(food_cost, 2),
        "activities": round(activities_cost, 2),
        "transport": round(transport_cost, 2),
        "total": round(total_cost, 2)
    }


@ToolAccessControl(
    tool_name="budget_calculator",
    allowed_agents=["budget_analyst", "travel_coordinator"]
)
def check_budget_feasibility(budget: float, estimated_cost: float) -> Dict[str, any]:
    """
    Check if budget is sufficient for estimated trip cost.

    Args:
        budget: Available budget
        estimated_cost: Estimated trip cost

    Returns:
        Dictionary with feasibility check and recommendations

    Raises:
        PermissionError: If agent doesn't have access to this tool
    """
    difference = budget - estimated_cost
    percentage = (budget / estimated_cost * 100) if estimated_cost > 0 else 100

    is_feasible = difference >= 0
    recommendation = ""

    if percentage >= 120:
        recommendation = "Budget is comfortable. Consider upgrading accommodations or adding activities."
    elif percentage >= 100:
        recommendation = "Budget is sufficient for this trip."
    elif percentage >= 80:
        recommendation = "Budget is tight. Consider budget accommodations or fewer activities."
    else:
        recommendation = "Budget insufficient. Recommend choosing a cheaper destination or reducing trip duration."

    return {
        "is_feasible": is_feasible,
        "budget": budget,
        "estimated_cost": estimated_cost,
        "difference": round(difference, 2),
        "budget_percentage": round(percentage, 2),
        "recommendation": recommendation
    }