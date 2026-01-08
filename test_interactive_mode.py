#!/usr/bin/env python3
"""Quick test of interactive mode functionality"""

import sys
import os

# Ensure we can import from src
sys.path.insert(0, os.path.dirname(__file__))

from src.interactive import ConversationalTravelPlanner

def test_interactive_initialization():
    """Test that ConversationalTravelPlanner can be instantiated"""
    print("✅ Test 1: Instantiate ConversationalTravelPlanner")
    planner = ConversationalTravelPlanner()
    assert planner.current_state is None
    assert planner.conversation_history == []
    assert planner.session_cost == 0.0
    print("   PASSED: Planner initialized successfully\n")
    return planner

def test_menu_display(planner):
    """Test that menu can be displayed"""
    print("✅ Test 2: Display menu (non-interactive)")
    try:
        # This should just print, not require input
        import io
        import sys
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()

        planner.show_menu()

        output = sys.stdout.getvalue()
        sys.stdout = old_stdout

        assert "WHAT WOULD YOU LIKE TO DO?" in output
        assert "🔄 Modify this trip" in output
        assert "💰 Change budget" in output
        print("   PASSED: Menu displayed correctly\n")
    except Exception as e:
        print(f"   FAILED: {e}\n")
        raise

def test_help_display(planner):
    """Test that help can be displayed"""
    print("✅ Test 3: Display help (non-interactive)")
    try:
        import io
        import sys
        old_stdout = sys.stdout
        sys.stdout = io.StringIO()

        planner.show_help()

        output = sys.stdout.getvalue()
        sys.stdout = old_stdout

        assert "HELP - AVAILABLE COMMANDS" in output
        assert "Planning Commands" in output
        print("   PASSED: Help displayed correctly\n")
    except Exception as e:
        print(f"   FAILED: {e}\n")
        raise

def test_handle_user_input(planner):
    """Test input handling logic"""
    print("✅ Test 4: Test user input handling logic")

    test_cases = [
        ("exit", "exit"),
        ("quit", "exit"),
        ("10", "exit"),
        ("help", "help"),
        ("?", "help"),
        ("1", "modify"),
        ("2", "budget"),
        ("3", "destination"),
        ("4", "dates"),
        ("5", "preferences"),
        ("6", "more_attractions"),
        ("7", "tips"),
        ("8", "new"),
        ("9", "save"),
        ("increase budget to $3000", "natural_modify"),
    ]

    for user_input, expected_action in test_cases:
        action = planner.handle_user_input(user_input)
        assert action == expected_action, f"Expected {expected_action}, got {action} for input '{user_input}'"
        print(f"   ✓ '{user_input}' -> '{action}'")

    print("   PASSED: All input handling correct\n")

def test_create_modified_request(planner):
    """Test creating modified requests"""
    print("✅ Test 5: Test creating modified requests")

    # Simulate a current state
    planner.current_state = {
        'user_input': {
            'destination': 'Paris',
            'start_date': '2024-06-01',
            'end_date': '2024-06-07',
            'budget': 2000,
            'travelers': 2,
            'preferences': ['culture', 'museums']
        }
    }

    # Test budget modification
    request = planner.create_modified_request(budget=3000)
    assert 'Paris' in request
    assert '$3000' in request
    assert '2 traveler(s)' in request
    print("   ✓ Budget modification works")

    # Test destination modification
    request = planner.create_modified_request(destination='Tokyo')
    assert 'Tokyo' in request
    assert '$2000' in request
    print("   ✓ Destination modification works")

    print("   PASSED: Modified request creation works\n")

def main():
    print("=" * 80)
    print("TESTING INTERACTIVE MODE FUNCTIONALITY")
    print("=" * 80)
    print()

    try:
        planner = test_interactive_initialization()
        test_menu_display(planner)
        test_help_display(planner)
        test_handle_user_input(planner)
        test_create_modified_request(planner)

        print("=" * 80)
        print("✅ ALL INTERACTIVE MODE TESTS PASSED!")
        print("=" * 80)
        print()
        print("🎯 Interactive mode is ready to use:")
        print("   python -m src.main -i")
        print()
        return 0

    except Exception as e:
        print("=" * 80)
        print(f"❌ TEST FAILED: {e}")
        print("=" * 80)
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())