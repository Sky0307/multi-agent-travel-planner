"""Main Entry Point for Travel Planning System"""
import json
import os
from datetime import datetime
from .workflow import run_travel_planning


def display_itinerary(final_state: dict):
    """
    Display the final itinerary in a user-friendly format.

    Args:
        final_state: Final state from workflow execution
    """
    if final_state.get("status") == "error":
        print("\n" + "❌ " * 20)
        print(f"ERROR: {final_state.get('error')}")
        print("❌ " * 20)
        return

    itinerary = final_state.get("final_itinerary")
    if not itinerary:
        print("\n❌ No itinerary generated")
        return

    print("\n" + "✨ " * 20)
    print("FINAL TRAVEL ITINERARY")
    print("✨ " * 20)

    # Basic info
    print(f"\n📍 Destination: {itinerary['destination']}")
    print(f"📅 Dates: {itinerary['dates']}")
    print(f"👥 Travelers: {itinerary['travelers']}")
    print(f"💰 Budget: ${itinerary['budget']} ({itinerary['budget_tier'].upper()} tier)")
    print(f"💵 Estimated Cost: ${itinerary['estimated_cost']:.2f}")

    # Summary
    print(f"\n📝 Summary:")
    print(f"   {itinerary.get('summary', 'No summary available')}")

    # Top attractions
    print(f"\n🎯 Top Attractions ({len(itinerary['top_attractions'])}):")
    for i, attr in enumerate(itinerary['top_attractions'], 1):
        priority_emoji = "🔴" if attr['priority'] == 'high' else "🟡" if attr['priority'] == 'medium' else "🟢"
        print(f"\n   {i}. {attr['name']} {priority_emoji}")
        print(f"      Type: {attr['type']} | Rating: {attr['rating']}★ | Cost: ${attr['cost']}")
        if attr.get('description'):
            print(f"      {attr['description']}")

    # Budget tips
    if itinerary.get('budget_tips'):
        print(f"\n💡 Budget Tips:")
        for tip in itinerary['budget_tips'][:5]:
            print(f"   • {tip}")

    # Local info
    if itinerary.get('local_info'):
        print(f"\n🌤️  Travel Info:")
        print(f"   {itinerary['local_info']}")

    # Recommendations
    if itinerary.get('recommendations'):
        print(f"\n🎯 Recommendations:")
        for rec in itinerary['recommendations'][:5]:
            print(f"   • {rec}")

    print("\n" + "✨ " * 20)


def save_itinerary_to_file(final_state: dict, filename: str = None):
    """
    Save the itinerary to a JSON file.

    Args:
        final_state: Final state from workflow
        filename: Output filename (default: itinerary_TIMESTAMP.json)
    """
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"itinerary_{timestamp}.json"

    filepath = os.path.join(os.path.dirname(__file__), '..', filename)

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(final_state, f, indent=2, default=str)

    print(f"\n💾 Itinerary saved to: {filename}")


def main():
    """Main function for CLI execution"""
    import sys

    # Check for interactive mode flag
    if len(sys.argv) > 1 and sys.argv[1] in ['-i', '--interactive', 'interactive']:
        print("\n🎯 Launching Interactive Mode...")
        from .interactive import ConversationalTravelPlanner
        planner = ConversationalTravelPlanner()
        planner.run_interactive_session()
        return

    # Example requests for testing
    example_requests = [
        "I want to visit Paris from June 1 to June 7, 2024. Budget is $2000 for 2 travelers. We love culture and museums.",
        "Plan a trip to Bali for 1 person from March 15 to March 22, 2024. Budget $1200. Interested in nature and beaches.",
        "Tokyo trip for 2 people, April 10-17, 2024. Budget $3500. We want temples, food, and technology."
    ]

    # Get user request from command line or use example
    if len(sys.argv) > 1:
        user_request = " ".join(sys.argv[1:])
    else:
        print("\n📋 No request provided. Using example request:")
        user_request = example_requests[0]
        print(f"   '{user_request}'")
        print("\n💡 Usage:")
        print("   One-shot mode: python -m src.main 'Your travel request here'")
        print("   Interactive mode: python -m src.main -i")

    # Run the workflow
    final_state = run_travel_planning(user_request)

    # Display results
    display_itinerary(final_state)

    # Save to file
    if final_state.get("status") == "complete":
        save_itinerary_to_file(final_state)

    return final_state


if __name__ == "__main__":
    main()