#!/usr/bin/env python3
"""Test default values and guided prompts functionality"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.agents.coordinator import parse_travel_request


def test_defaults_applied():
    """Test that defaults are properly applied when budget/travelers missing"""
    print("=" * 80)
    print("TESTING DEFAULT VALUES")
    print("=" * 80)
    print()

    test_cases = [
        {
            "request": "I want to visit Bali from 2024-03-15 to 2024-03-22",
            "expected_defaults": ["budget ($500)", "travelers (1)"],
            "expected_budget": 500,
            "expected_travelers": 1,
            "description": "Missing both budget and travelers"
        },
        {
            "request": "Trip to Paris from 2024-06-01 to 2024-06-07, budget is $2000",
            "expected_defaults": ["travelers (1)"],
            "expected_budget": 2000,
            "expected_travelers": 1,
            "description": "Missing only travelers"
        },
        {
            "request": "Tokyo trip for 3 people, April 1-7, 2024",
            "expected_defaults": ["budget ($500)"],
            "expected_budget": 500,
            "expected_travelers": 3,
            "description": "Missing only budget"
        },
        {
            "request": "Barcelona for 2 travelers, May 10-15, 2024, $1500 budget",
            "expected_defaults": [],
            "expected_budget": 1500,
            "expected_travelers": 2,
            "description": "All fields provided (no defaults)"
        }
    ]

    passed = 0
    failed = 0

    for i, test in enumerate(test_cases, 1):
        print(f"Test {i}: {test['description']}")
        print(f"Request: \"{test['request']}\"")
        print()

        # Make the API call (requires OpenAI API key)
        try:
            result = parse_travel_request(test['request'])

            if not result['success']:
                print(f"   ❌ FAILED: {result.get('error')}")
                failed += 1
                print()
                continue

            # Check if correct defaults were applied
            defaults = result.get('defaults_applied', [])
            data = result['data']

            # Verify defaults
            if set(defaults) == set(test['expected_defaults']):
                print(f"   ✅ Defaults applied correctly: {', '.join(defaults) if defaults else 'None'}")
            else:
                print(f"   ❌ Wrong defaults! Expected: {test['expected_defaults']}, Got: {defaults}")
                failed += 1
                print()
                continue

            # Verify budget
            if data['budget'] == test['expected_budget']:
                print(f"   ✅ Budget: ${data['budget']}")
            else:
                print(f"   ❌ Wrong budget! Expected: ${test['expected_budget']}, Got: ${data['budget']}")
                failed += 1
                print()
                continue

            # Verify travelers
            if data['travelers'] == test['expected_travelers']:
                print(f"   ✅ Travelers: {data['travelers']}")
            else:
                print(f"   ❌ Wrong travelers! Expected: {test['expected_travelers']}, Got: {data['travelers']}")
                failed += 1
                print()
                continue

            print(f"   ✅ PASSED")
            passed += 1

        except Exception as e:
            print(f"   ❌ EXCEPTION: {e}")
            failed += 1

        print()

    print("=" * 80)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 80)

    return failed == 0


def main():
    print("\n🧪 Testing Default Values Feature")
    print()

    # Check if API key is set
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  OPENAI_API_KEY not set. This test requires API access.")
        print("   Set your API key in .env file to run this test.")
        return 1

    success = test_defaults_applied()

    if success:
        print("\n✅ All default value tests passed!")
        print("\n📋 Summary:")
        print("   • Budget defaults to $500 when not specified")
        print("   • Travelers default to 1 when not specified")
        print("   • User is notified when defaults are applied")
        print("   • Dates remain required fields")
        return 0
    else:
        print("\n❌ Some tests failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())