"""Budget Analyst Agent - Handles financial planning and cost optimization"""
from typing import Dict, Any
from datetime import datetime
from .utils import call_llm, parse_json_response
from ..tools.budget_tool import (
    calculate_budget_breakdown,
    estimate_trip_cost,
    check_budget_feasibility
)

# Agent configuration
AGENT_ID = "budget_analyst"
MAX_TOKENS = 250

# Ultra-optimized system prompt (< 100 tokens)
SYSTEM_PROMPT = """You are a budget analyst.
Allocate budgets: accommodation 35%, food 25%, activities 25%, transport 15%.
Recommend cost-saving tips based on budget level.
Return JSON only with budget_tier (budget/mid/luxury) and tips list."""


def analyze_budget(
    total_budget: float,
    destination_info: Dict[str, Any],
    num_travelers: int,
    num_nights: int
) -> Dict[str, Any]:
    """
    Analyze budget and provide recommendations.

    Args:
        total_budget: Total available budget in USD
        destination_info: Destination pricing information
        num_travelers: Number of travelers
        num_nights: Number of nights

    Returns:
        Budget analysis with breakdown and recommendations
    """
    # Get budget breakdown using tool
    breakdown = calculate_budget_breakdown(AGENT_ID, total_budget)

    # Estimate trip cost for different tiers
    budget_estimate = estimate_trip_cost(
        AGENT_ID,
        destination_info,
        num_nights,
        num_travelers,
        hotel_tier="budget",
        meal_tier="budget"
    )

    mid_estimate = estimate_trip_cost(
        AGENT_ID,
        destination_info,
        num_nights,
        num_travelers,
        hotel_tier="mid",
        meal_tier="mid"
    )

    luxury_estimate = estimate_trip_cost(
        AGENT_ID,
        destination_info,
        num_nights,
        num_travelers,
        hotel_tier="luxury",
        meal_tier="luxury"
    )

    # Determine appropriate tier
    if total_budget >= luxury_estimate["total"]:
        recommended_tier = "luxury"
        hotel_tier = "luxury"
        meal_tier = "luxury"
    elif total_budget >= mid_estimate["total"]:
        recommended_tier = "mid"
        hotel_tier = "mid"
        meal_tier = "mid"
    else:
        recommended_tier = "budget"
        hotel_tier = "budget"
        meal_tier = "budget"

    # Get final estimate with recommended tier
    estimated_cost = estimate_trip_cost(
        AGENT_ID,
        destination_info,
        num_nights,
        num_travelers,
        hotel_tier=hotel_tier,
        meal_tier=meal_tier
    )

    # Check feasibility
    feasibility = check_budget_feasibility(AGENT_ID, total_budget, estimated_cost["total"])

    # Get AI recommendations
    user_message = f"""Analyze this budget and provide 3-5 cost-saving tips in JSON format.

Total Budget: ${total_budget}
Estimated Cost: ${estimated_cost['total']}
Tier: {recommended_tier}
Feasible: {feasibility['is_feasible']}

Return JSON: {{"budget_tier": "{recommended_tier}", "tips": ["tip1", "tip2", ...]}}"""

    result = call_llm(
        system_prompt=SYSTEM_PROMPT,
        user_message=user_message,
        agent_id=AGENT_ID,
        max_tokens=MAX_TOKENS
    )

    tips = []
    if result["success"]:
        parsed = parse_json_response(result["response"])
        if parsed and "tips" in parsed:
            tips = parsed["tips"]

    # Fallback tips if LLM fails
    if not tips:
        if recommended_tier == "budget":
            tips = [
                "Book hostels or budget hotels in advance",
                "Eat at local markets and street food",
                "Use public transportation",
                "Look for free attractions and walking tours"
            ]
        elif recommended_tier == "mid":
            tips = [
                "Book hotels with breakfast included",
                "Mix fine dining with local restaurants",
                "Consider multi-attraction passes",
                "Book activities online for discounts"
            ]
        else:
            tips = [
                "Book luxury hotels with package deals",
                "Try Michelin-starred restaurants",
                "Consider private tours and experiences",
                "Upgrade to business class flights if budget allows"
            ]

    return {
        "success": True,
        "breakdown": breakdown,
        "estimated_cost": estimated_cost,
        "recommended_tier": recommended_tier,
        "feasibility": feasibility,
        "tips": tips,
        "tokens": result.get("total_tokens", 0),
        "cost": result.get("cost", 0.0)
    }


def calculate_daily_budget(total_budget: float, num_nights: int) -> Dict[str, float]:
    """
    Calculate daily budget allocation.

    Args:
        total_budget: Total trip budget
        num_nights: Number of nights

    Returns:
        Daily budget breakdown
    """
    num_days = num_nights + 1  # Include departure day
    breakdown = calculate_budget_breakdown(AGENT_ID, total_budget)

    return {
        "total_daily": round(total_budget / num_days, 2),
        "accommodation_daily": round(breakdown["accommodation"] / num_nights, 2) if num_nights > 0 else 0,
        "food_daily": round(breakdown["food"] / num_days, 2),
        "activities_daily": round(breakdown["activities"] / num_days, 2),
        "num_days": num_days
    }