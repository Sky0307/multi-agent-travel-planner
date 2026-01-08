"""LangGraph Workflow for Travel Planning System"""
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from datetime import datetime

from .state.schema import TravelState
from .agents.coordinator import parse_travel_request, compile_final_itinerary
from .agents.budget_analyst import analyze_budget
from .agents.researcher import research_destination, enhance_attractions_with_descriptions


def create_travel_planning_workflow():
    """
    Create the LangGraph workflow for travel planning.

    Workflow:
    START → Parse Input → Budget Analysis (parallel) → Research → Compile → END
                              ↓
    Returns:
        Compiled StateGraph
    """
    # Initialize workflow
    workflow = StateGraph(dict)  # Using dict instead of TypedDict for LangGraph compatibility

    # Define nodes
    workflow.add_node("parse_input", parse_input_node)
    workflow.add_node("analyze_budget", analyze_budget_node)
    workflow.add_node("research_destination", research_destination_node)
    workflow.add_node("compile_itinerary", compile_itinerary_node)

    # Define edges (linear flow with error handling)
    workflow.set_entry_point("parse_input")
    workflow.add_edge("parse_input", "analyze_budget")
    workflow.add_edge("analyze_budget", "research_destination")
    workflow.add_edge("research_destination", "compile_itinerary")
    workflow.add_edge("compile_itinerary", END)

    # Compile the graph
    return workflow.compile()


# Node implementations

def parse_input_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Node 1: Parse user input into structured format.

    Args:
        state: Current state with 'user_request' key

    Returns:
        Updated state with user_input parsed
    """
    print("\n" + "="*60)
    print("STEP 1: PARSING USER REQUEST")
    print("="*60)

    user_request = state.get("user_request", "")

    if not user_request:
        return {
            **state,
            "error": "No user request provided",
            "status": "error"
        }

    # Parse the request using coordinator agent
    result = parse_travel_request(user_request)

    if result["success"]:
        print(f"✅ Successfully parsed travel request")
        print(f"   Destination: {result['data']['destination']}")
        print(f"   Budget: ${result['data']['budget']}")
        print(f"   Travelers: {result['data']['travelers']}")
        print(f"   Dates: {result['data']['start_date']} to {result['data']['end_date']}")

        # Notify user of any defaults applied
        if result.get("defaults_applied"):
            print(f"\n   ℹ️  Default values applied for: {', '.join(result['defaults_applied'])}")

        return {
            **state,
            "user_input": result["data"],
            "status": "parsed",
            "error": None
        }
    else:
        print(f"❌ Failed to parse request: {result.get('error')}")
        return {
            **state,
            "error": result.get("error"),
            "status": "error"
        }


def analyze_budget_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Node 2: Analyze budget and create breakdown.

    Args:
        state: Current state with user_input

    Returns:
        Updated state with budget_breakdown and analysis
    """
    print("\n" + "="*60)
    print("STEP 2: ANALYZING BUDGET")
    print("="*60)

    user_input = state.get("user_input")
    if not user_input:
        return {
            **state,
            "error": "No user input to analyze",
            "status": "error"
        }

    # Calculate number of nights
    try:
        start = datetime.strptime(user_input["start_date"], "%Y-%m-%d")
        end = datetime.strptime(user_input["end_date"], "%Y-%m-%d")
        num_nights = (end - start).days
    except:
        num_nights = 3  # Default fallback

    # First get destination info for analysis
    from .tools.search_tool import get_destination_info
    try:
        dest_info = get_destination_info("budget_analyst", user_input["destination"])
    except Exception as e:
        print(f"⚠️  Could not get destination info: {e}")
        # Use fallback
        dest_info = {
            "hotels": {"budget": {"price_per_night": 80}, "mid": {"price_per_night": 150}, "luxury": {"price_per_night": 300}},
            "avg_meal_cost": {"budget": 15, "mid": 30, "luxury": 60},
            "avg_flight_cost": 500
        }

    # Analyze budget
    result = analyze_budget(
        total_budget=user_input["budget"],
        destination_info=dest_info,
        num_travelers=user_input["travelers"],
        num_nights=num_nights
    )

    if result["success"]:
        print(f"✅ Budget analysis complete")
        print(f"   Recommended tier: {result['recommended_tier']}")
        print(f"   Estimated cost: ${result['estimated_cost']['total']}")
        print(f"   Budget feasible: {result['feasibility']['is_feasible']}")

        return {
            **state,
            "budget_breakdown": result["breakdown"],
            "budget_analysis": {
                "recommended_tier": result["recommended_tier"],
                "estimated_cost": result["estimated_cost"],
                "feasibility": result["feasibility"],
                "tips": result["tips"]
            },
            "status": "budget_analyzed"
        }
    else:
        print(f"⚠️  Budget analysis had issues, using defaults")
        # Provide fallback
        from .tools.budget_tool import calculate_budget_breakdown
        breakdown = calculate_budget_breakdown("budget_analyst", user_input["budget"])
        return {
            **state,
            "budget_breakdown": breakdown,
            "budget_analysis": {"recommended_tier": "mid", "tips": ["Book early"]},
            "status": "budget_analyzed"
        }


def research_destination_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Node 3: Research destination and find attractions.

    Args:
        state: Current state with user_input and budget_analysis

    Returns:
        Updated state with research_results
    """
    print("\n" + "="*60)
    print("STEP 3: RESEARCHING DESTINATION")
    print("="*60)

    user_input = state.get("user_input")
    budget_analysis = state.get("budget_analysis", {})

    if not user_input:
        return {
            **state,
            "error": "No user input for research",
            "status": "error"
        }

    # Research destination
    result = research_destination(
        destination=user_input["destination"],
        preferences=user_input.get("preferences", []),
        budget_tier=budget_analysis.get("recommended_tier", "mid")
    )

    if result["success"]:
        print(f"✅ Found {len(result['attractions'])} attractions")
        for attr in result['attractions'][:3]:
            print(f"   - {attr['name']} ({attr['rating']}★, ${attr['cost_usd']})")

        # Enhance with AI descriptions (optional, may use LLM)
        enhanced = enhance_attractions_with_descriptions(
            result['attractions'],
            user_input.get("preferences", [])
        )

        if enhanced["success"]:
            print(f"✅ Enhanced {len(enhanced['enhanced_attractions'])} attractions with descriptions")
            attractions = enhanced['enhanced_attractions']
        else:
            attractions = result['attractions']
            # Add basic descriptions
            for attr in attractions:
                if 'description' not in attr:
                    attr['description'] = f"Popular {attr['type']} with {attr['rating']}★ rating"
                if 'priority' not in attr:
                    attr['priority'] = 'medium'

        return {
            **state,
            "research_results": {
                "attractions": attractions,
                "destination_info": result["destination_info"],
                "local_info": result["destination_info"]["season_info"]
            },
            "status": "researched"
        }
    else:
        print(f"❌ Research failed: {result.get('error')}")
        return {
            **state,
            "error": result.get("error"),
            "status": "error"
        }


def compile_itinerary_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Node 4: Compile final itinerary from all gathered information.

    Args:
        state: Current state with all collected information

    Returns:
        Updated state with final_itinerary
    """
    print("\n" + "="*60)
    print("STEP 4: COMPILING FINAL ITINERARY")
    print("="*60)

    user_input = state.get("user_input")
    budget_breakdown = state.get("budget_breakdown")
    research_results = state.get("research_results")
    budget_analysis = state.get("budget_analysis", {})

    if not all([user_input, budget_breakdown, research_results]):
        return {
            **state,
            "error": "Missing required data for compilation",
            "status": "error"
        }

    # Compile using coordinator agent
    result = compile_final_itinerary(
        user_input=user_input,
        budget_breakdown=budget_breakdown,
        attractions=research_results["attractions"],
        destination_info=research_results.get("destination_info", {})
    )

    # Create final itinerary structure
    final_itinerary = {
        "destination": user_input["destination"],
        "dates": f"{user_input['start_date']} to {user_input['end_date']}",
        "travelers": user_input["travelers"],
        "budget": budget_breakdown["total"],
        "estimated_cost": budget_analysis.get("estimated_cost", {}).get("total", 0),
        "budget_tier": budget_analysis.get("recommended_tier", "mid"),
        "top_attractions": [
            {
                "name": attr["name"],
                "type": attr["type"],
                "rating": attr["rating"],
                "cost": attr["cost_usd"],
                "description": attr.get("description", ""),
                "priority": attr.get("priority", "medium")
            }
            for attr in research_results["attractions"][:5]
        ],
        "budget_tips": budget_analysis.get("tips", []),
        "local_info": research_results.get("local_info", ""),
        "summary": result.get("data", {}).get("summary", f"Trip to {user_input['destination']} for {user_input['travelers']} travelers"),
        "recommendations": result.get("data", {}).get("recommendations", budget_analysis.get("tips", []))
    }

    print(f"✅ Final itinerary compiled successfully")
    print(f"   Destination: {final_itinerary['destination']}")
    print(f"   Budget: ${final_itinerary['budget']} ({final_itinerary['budget_tier']} tier)")
    print(f"   Top {len(final_itinerary['top_attractions'])} attractions selected")

    return {
        **state,
        "final_itinerary": final_itinerary,
        "status": "complete"
    }


# Main execution function

def run_travel_planning(user_request: str) -> Dict[str, Any]:
    """
    Main function to run the entire travel planning workflow.

    Args:
        user_request: Natural language travel request from user

    Returns:
        Final state with complete itinerary
    """
    print("\n" + "🌍 " * 20)
    print("TRAVEL PLANNING MULTI-AGENT SYSTEM")
    print("🌍 " * 20)

    # Create workflow
    app = create_travel_planning_workflow()

    # Initial state
    initial_state = {
        "user_request": user_request,
        "status": "started",
        "error": None
    }

    # Run workflow
    try:
        final_state = app.invoke(initial_state)
        return final_state
    except Exception as e:
        print(f"\n❌ Workflow execution failed: {e}")
        return {
            **initial_state,
            "error": str(e),
            "status": "error"
        }