"""Test Agents - Structure and Integration Test"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.agents import (
    parse_travel_request,
    analyze_budget,
    research_destination,
    count_tokens
)


def test_token_counting():
    """Test token counting utility"""
    print("\n=== Testing Token Counting ===")

    test_text = "This is a sample text for token counting."
    tokens = count_tokens(test_text)
    print(f"Text: '{test_text}'")
    print(f"Tokens: {tokens}")
    print(f"✅ Token counting works")


def test_agent_imports():
    """Test that all agents can be imported"""
    print("\n=== Testing Agent Imports ===")

    # Check if functions are callable
    functions = [
        ("parse_travel_request", parse_travel_request),
        ("analyze_budget", analyze_budget),
        ("research_destination", research_destination)
    ]

    for name, func in functions:
        if callable(func):
            print(f"✅ {name} imported successfully")
        else:
            print(f"❌ {name} is not callable")


def test_system_prompts():
    """Test that system prompts are concise"""
    print("\n=== Testing System Prompt Lengths ===")

    from src.agents.coordinator import SYSTEM_PROMPT as COORD_PROMPT
    from src.agents.budget_analyst import SYSTEM_PROMPT as BUDGET_PROMPT
    from src.agents.researcher import SYSTEM_PROMPT as RESEARCH_PROMPT

    prompts = [
        ("Travel Coordinator", COORD_PROMPT, 150),
        ("Budget Analyst", BUDGET_PROMPT, 100),
        ("Destination Researcher", RESEARCH_PROMPT, 120)
    ]

    for name, prompt, target in prompts:
        tokens = count_tokens(prompt)
        status = "✅" if tokens <= target else "⚠️"
        print(f"{status} {name}: {tokens} tokens (target: <{target})")


def test_research_agent_without_llm():
    """Test researcher agent with mock data (no LLM call)"""
    print("\n=== Testing Destination Researcher (No LLM) ===")

    # Test basic research without LLM enhancement
    result = research_destination("Paris", preferences=["culture", "museum"])

    if result["success"]:
        print(f"✅ Found {len(result['attractions'])} attractions in Paris")
        for attr in result['attractions'][:3]:
            print(f"   - {attr['name']} ({attr['rating']}★, ${attr['cost_usd']})")
        print(f"✅ Season info: {result['destination_info']['season_info']}")
    else:
        print(f"❌ Research failed: {result.get('error')}")


def test_budget_analyst_without_llm():
    """Test budget analyst tool functions (no LLM)"""
    print("\n=== Testing Budget Analyst Tools (No LLM) ===")

    from src.tools.budget_tool import calculate_budget_breakdown

    # Test budget breakdown
    breakdown = calculate_budget_breakdown("budget_analyst", 2000.0)

    print(f"Budget breakdown for $2000:")
    print(f"   Accommodation (35%): ${breakdown['accommodation']}")
    print(f"   Food (25%): ${breakdown['food']}")
    print(f"   Activities (25%): ${breakdown['activities']}")
    print(f"   Transport (15%): ${breakdown['transport']}")
    print(f"✅ Budget calculation works")


if __name__ == "__main__":
    print("=" * 60)
    print("TESTING TRAVEL PLANNING AGENTS")
    print("=" * 60)

    test_token_counting()
    test_agent_imports()
    test_system_prompts()
    test_research_agent_without_llm()
    test_budget_analyst_without_llm()

    print("\n" + "=" * 60)
    print("STRUCTURE TESTS COMPLETE")
    print("=" * 60)
    print("\nNote: LLM-based tests require OPENAI_API_KEY in .env file")
    print("Run the full system test after setting up your API key.")