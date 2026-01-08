"""Test Tools and Access Control"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.tools import (
    search_attractions,
    get_destination_info,
    calculate_budget_breakdown,
    check_budget_feasibility
)


def test_search_tool_access_control():
    """Test that search tool enforces access control"""
    print("\n=== Testing Search Tool Access Control ===")

    # Test 1: Authorized agent (destination_researcher)
    print("\n1. Authorized agent 'destination_researcher' accessing search_tool:")
    try:
        results = search_attractions("destination_researcher", "Paris")
        print(f"   ✅ SUCCESS: Found {len(results)} attractions")
        for attr in results[:2]:
            print(f"      - {attr['name']} ({attr['rating']}★)")
    except PermissionError as e:
        print(f"   ❌ UNEXPECTED ERROR: {e}")

    # Test 2: Unauthorized agent (budget_analyst)
    print("\n2. Unauthorized agent 'budget_analyst' accessing search_tool:")
    try:
        results = search_attractions("budget_analyst", "Paris")
        print(f"   ❌ UNEXPECTED SUCCESS: Should have been denied!")
    except PermissionError as e:
        print(f"   ✅ ACCESS DENIED (as expected): {str(e)[:80]}...")


def test_budget_tool_access_control():
    """Test that budget tool enforces access control"""
    print("\n=== Testing Budget Tool Access Control ===")

    # Test 1: Authorized agent (budget_analyst)
    print("\n1. Authorized agent 'budget_analyst' accessing budget_calculator:")
    try:
        breakdown = calculate_budget_breakdown("budget_analyst", 2000.0)
        print(f"   ✅ SUCCESS: Budget breakdown calculated")
        print(f"      Total: ${breakdown['total']}")
        print(f"      Accommodation: ${breakdown['accommodation']}")
        print(f"      Food: ${breakdown['food']}")
    except PermissionError as e:
        print(f"   ❌ UNEXPECTED ERROR: {e}")

    # Test 2: Unauthorized agent (destination_researcher)
    print("\n2. Unauthorized agent 'destination_researcher' accessing budget_calculator:")
    try:
        breakdown = calculate_budget_breakdown("destination_researcher", 2000.0)
        print(f"   ❌ UNEXPECTED SUCCESS: Should have been denied!")
    except PermissionError as e:
        print(f"   ✅ ACCESS DENIED (as expected): {str(e)[:80]}...")


def test_tool_functionality():
    """Test that tools work correctly"""
    print("\n=== Testing Tool Functionality ===")

    # Test search tool
    print("\n1. Search for Tokyo attractions with 'temple' preference:")
    results = search_attractions("destination_researcher", "Tokyo", ["temple"])
    print(f"   Found {len(results)} attractions:")
    for attr in results[:3]:
        print(f"   - {attr['name']} ({attr['type']}, {attr['rating']}★, ${attr['cost_usd']})")

    # Test destination info
    print("\n2. Get Bali destination info:")
    info = get_destination_info("destination_researcher", "Bali")
    print(f"   Hotels - Budget: ${info['hotels']['budget']['price_per_night']}/night")
    print(f"   Avg Flight: ${info['avg_flight_cost']}")
    print(f"   Season: {info['season_info']}")

    # Test budget breakdown
    print("\n3. Calculate budget breakdown for $1500:")
    breakdown = calculate_budget_breakdown("budget_analyst", 1500.0)
    print(f"   Accommodation (35%): ${breakdown['accommodation']}")
    print(f"   Food (25%): ${breakdown['food']}")
    print(f"   Activities (25%): ${breakdown['activities']}")
    print(f"   Transport (15%): ${breakdown['transport']}")

    # Test budget feasibility
    print("\n4. Check budget feasibility ($2000 budget, $1800 estimated):")
    check = check_budget_feasibility("budget_analyst", 2000.0, 1800.0)
    print(f"   Feasible: {check['is_feasible']}")
    print(f"   Difference: ${check['difference']}")
    print(f"   Recommendation: {check['recommendation']}")


if __name__ == "__main__":
    print("=" * 60)
    print("TESTING TRAVEL PLANNING TOOLS WITH ACCESS CONTROL")
    print("=" * 60)

    test_search_tool_access_control()
    test_budget_tool_access_control()
    test_tool_functionality()

    print("\n" + "=" * 60)
    print("ALL TESTS COMPLETE")
    print("=" * 60)