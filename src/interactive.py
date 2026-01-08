"""Interactive Conversational Interface for Travel Planning"""
import json
from datetime import datetime
from typing import Dict, Any, Optional

from .workflow import run_travel_planning
from .main import display_itinerary


class ConversationalTravelPlanner:
    """
    Interactive conversational interface for travel planning.
    Allows users to refine and modify their travel plans through multiple interactions.
    """

    def __init__(self):
        self.current_state: Optional[Dict[str, Any]] = None
        self.conversation_history = []
        self.session_cost = 0.0

    def welcome_message(self):
        """Display welcome message"""
        print("\n" + "✈️ " * 25)
        print(" " * 15 + "TRAVEL PLANNING AI ASSISTANT")
        print(" " * 20 + "(Multi-Agent System)")
        print("✈️ " * 25)
        print("\n👋 Hello! I'm your AI travel planning assistant.")
        print("   I'll help you plan your perfect trip with personalized recommendations.")
        print("\n💡 Tips:")
        print("   • Tell me your destination, dates, budget, and preferences")
        print("   • You can refine your trip at any time")
        print("   • Type 'help' for available commands")
        print("   • Type 'exit' or 'quit' to end")

    def get_initial_request(self) -> str:
        """Get initial travel request from user with guided prompts"""
        print("\n" + "-" * 80)
        print("📝 PLAN YOUR TRIP")
        print("-" * 80)

        # Option 1: Free-form input
        print("\nYou can either:")
        print("1. Enter a complete request (e.g., \"Paris for 2, June 1-7, $2000, love museums\")")
        print("2. Press ENTER to use guided prompts")
        print("\nYour request (or press ENTER): ", end="")

        user_input = input().strip()

        # If user provided full request, return it
        if user_input:
            return user_input

        # Otherwise, guide them through each field
        print("\n" + "-" * 80)
        print("Let's plan your trip step by step:")
        print("-" * 80)

        # Get destination (required)
        print("\n📍 Where do you want to go?")
        from .tools.search_tool import get_available_destinations
        destinations = get_available_destinations()
        print("   Available: " + ", ".join(destinations))
        print("   Destination: ", end="")
        destination = input().strip()
        if not destination:
            print("   ⚠️  Using default: Paris")
            destination = "Paris"

        # Get dates (required - prompt until provided)
        print("\n📅 When are you traveling?")
        start_date = ""
        while not start_date:
            print("   Start date (YYYY-MM-DD): ", end="")
            start_date = input().strip()
            if not start_date:
                print("   ⚠️  Start date is required!")

        end_date = ""
        while not end_date:
            print("   End date (YYYY-MM-DD): ", end="")
            end_date = input().strip()
            if not end_date:
                print("   ⚠️  End date is required!")

        # Get budget (optional with default)
        print("\n💰 What's your budget?")
        print("   Budget in USD (press ENTER for default $500): $", end="")
        budget_input = input().strip()
        if budget_input:
            try:
                budget = float(budget_input.replace('$', '').replace(',', ''))
            except ValueError:
                print("   ⚠️  Invalid budget, using default: $500")
                budget = 500
        else:
            print("   ℹ️  Using default budget: $500")
            budget = 500

        # Get travelers (optional with default)
        print("\n👥 How many travelers?")
        print("   Number of travelers (press ENTER for default 1): ", end="")
        travelers_input = input().strip()
        if travelers_input:
            try:
                travelers = int(travelers_input)
            except ValueError:
                print("   ⚠️  Invalid number, using default: 1")
                travelers = 1
        else:
            print("   ℹ️  Using default: 1 traveler")
            travelers = 1

        # Get preferences (optional)
        print("\n🎯 What are your interests? (optional)")
        print("   Examples: culture, food, nature, adventure, beaches, museums")
        print("   Your interests (comma-separated, or press ENTER to skip): ", end="")
        preferences_input = input().strip()

        # Build the natural language request
        request = (
            f"I want to visit {destination} "
            f"from {start_date} to {end_date}. "
            f"Budget is ${budget} for {travelers} traveler(s)."
        )

        if preferences_input:
            preferences = [p.strip() for p in preferences_input.split(',')]
            request += f" I'm interested in {', '.join(preferences)}."

        print("\n" + "-" * 80)
        print("✅ Trip details captured:")
        print(f"   📍 Destination: {destination}")
        print(f"   📅 Dates: {start_date} to {end_date}")
        print(f"   💰 Budget: ${budget}")
        print(f"   👥 Travelers: {travelers}")
        if preferences_input:
            print(f"   🎯 Interests: {preferences_input}")
        print("-" * 80)

        return request

    def show_menu(self):
        """Display interactive menu"""
        print("\n" + "=" * 80)
        print("WHAT WOULD YOU LIKE TO DO?")
        print("=" * 80)
        print("\n1. 🔄 Modify this trip")
        print("2. 💰 Change budget")
        print("3. 📍 Change destination")
        print("4. 📅 Change dates")
        print("5. 🎯 Add/change preferences")
        print("6. 🔍 See more attractions")
        print("7. 💡 Get budget tips")
        print("8. ✨ Start new trip planning")
        print("9. 💾 Save itinerary to file")
        print("10. ❌ Exit")
        print("\nOr just type what you want to change (e.g., \"increase budget to $3000\")")
        print("\nYour choice: ", end="")

    def handle_user_input(self, user_input: str) -> str:
        """
        Handle user input and determine action.

        Returns: action type ('modify', 'new', 'exit', 'help', etc.)
        """
        user_input_lower = user_input.lower().strip()

        # Exit commands
        if user_input_lower in ['exit', 'quit', '10', 'q']:
            return 'exit'

        # Help
        if user_input_lower in ['help', 'h', '?']:
            return 'help'

        # Menu options
        if user_input_lower in ['1', 'modify', 'change', 'refine']:
            return 'modify'
        elif user_input_lower in ['2', 'budget', 'change budget']:
            return 'budget'
        elif user_input_lower in ['3', 'destination', 'change destination']:
            return 'destination'
        elif user_input_lower in ['4', 'dates', 'change dates']:
            return 'dates'
        elif user_input_lower in ['5', 'preferences', 'interests']:
            return 'preferences'
        elif user_input_lower in ['6', 'more', 'attractions', 'more attractions']:
            return 'more_attractions'
        elif user_input_lower in ['7', 'tips', 'budget tips']:
            return 'tips'
        elif user_input_lower in ['8', 'new', 'new trip', 'start over']:
            return 'new'
        elif user_input_lower in ['9', 'save', 'save itinerary']:
            return 'save'

        # Natural language modification
        return 'natural_modify'

    def modify_budget(self) -> str:
        """Get new budget from user"""
        print("\n💰 Current budget: $", end="")
        if self.current_state and self.current_state.get('user_input'):
            print(self.current_state['user_input']['budget'])
        else:
            print("Not set")

        print("\nNew budget (USD): $", end="")
        new_budget = input().strip()

        try:
            budget_value = float(new_budget.replace('$', '').replace(',', ''))
            return self.create_modified_request(budget=budget_value)
        except ValueError:
            print("❌ Invalid budget. Please enter a number.")
            return None

    def modify_destination(self) -> str:
        """Get new destination from user"""
        print("\n📍 Available destinations:")
        from .tools.search_tool import get_available_destinations
        destinations = get_available_destinations()
        for i, dest in enumerate(destinations, 1):
            print(f"   {i}. {dest}")

        print("\nNew destination: ", end="")
        new_dest = input().strip()

        return self.create_modified_request(destination=new_dest)

    def modify_dates(self) -> str:
        """Get new dates from user"""
        print("\n📅 Current dates: ", end="")
        if self.current_state and self.current_state.get('user_input'):
            ui = self.current_state['user_input']
            print(f"{ui['start_date']} to {ui['end_date']}")
        else:
            print("Not set")

        print("\nNew start date (YYYY-MM-DD): ", end="")
        start = input().strip()
        print("New end date (YYYY-MM-DD): ", end="")
        end = input().strip()

        return self.create_modified_request(start_date=start, end_date=end)

    def modify_preferences(self) -> str:
        """Get new preferences from user"""
        print("\n🎯 Examples: culture, food, nature, adventure, beaches, museums, nightlife")
        print("\nEnter your interests (comma-separated): ", end="")
        prefs = input().strip()

        preferences = [p.strip() for p in prefs.split(',')]
        return self.create_modified_request(preferences=preferences)

    def create_modified_request(self, **kwargs) -> str:
        """Create a modified request based on current state and changes"""
        if not self.current_state or not self.current_state.get('user_input'):
            return None

        ui = self.current_state['user_input'].copy()

        # Update with new values
        for key, value in kwargs.items():
            ui[key] = value

        # Create natural language request
        request = (
            f"I want to visit {ui.get('destination', 'Paris')} "
            f"from {ui.get('start_date', '2024-06-01')} to {ui.get('end_date', '2024-06-07')}. "
            f"Budget is ${ui.get('budget', 2000)} for {ui.get('travelers', 2)} traveler(s). "
        )

        if ui.get('preferences'):
            request += f"I'm interested in {', '.join(ui['preferences'])}."

        return request

    def show_more_attractions(self):
        """Show additional attractions from research results"""
        if not self.current_state or not self.current_state.get('research_results'):
            print("\n❌ No research results available. Please plan a trip first.")
            return

        attractions = self.current_state['research_results']['attractions']
        itinerary = self.current_state.get('final_itinerary', {})
        shown = itinerary.get('top_attractions', [])
        shown_names = [a['name'] for a in shown]

        # Find attractions not shown yet
        additional = [a for a in attractions if a['name'] not in shown_names]

        if not additional:
            print("\n✅ All available attractions are already shown!")
        else:
            print("\n🔍 ADDITIONAL ATTRACTIONS")
            print("=" * 80)
            for i, attr in enumerate(additional[:5], 1):
                print(f"\n{i}. {attr['name']}")
                print(f"   Type: {attr['type']} | Rating: {attr['rating']}★ | Cost: ${attr['cost_usd']}")
                if attr.get('description'):
                    print(f"   {attr['description']}")

    def show_budget_tips(self):
        """Show detailed budget tips"""
        if not self.current_state or not self.current_state.get('budget_analysis'):
            print("\n❌ No budget analysis available. Please plan a trip first.")
            return

        analysis = self.current_state['budget_analysis']
        print("\n💡 BUDGET TIPS & RECOMMENDATIONS")
        print("=" * 80)

        # Show tier
        print(f"\nRecommended Tier: {analysis.get('recommended_tier', 'mid').upper()}")

        # Show feasibility
        if analysis.get('feasibility'):
            feas = analysis['feasibility']
            print(f"\nBudget Status:")
            print(f"  Available: ${feas['budget']}")
            print(f"  Estimated: ${feas['estimated_cost']}")
            print(f"  Difference: ${feas['difference']}")
            print(f"  Status: {feas['recommendation']}")

        # Show tips
        if analysis.get('tips'):
            print(f"\n💡 Money-Saving Tips:")
            for i, tip in enumerate(analysis['tips'], 1):
                print(f"  {i}. {tip}")

    def save_current_itinerary(self):
        """Save current itinerary to JSON file"""
        if not self.current_state:
            print("\n❌ No itinerary to save. Please plan a trip first.")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"itinerary_{timestamp}.json"

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.current_state, f, indent=2, default=str)

        print(f"\n💾 Itinerary saved to: {filename}")

    def show_help(self):
        """Display help information"""
        print("\n" + "=" * 80)
        print("HELP - AVAILABLE COMMANDS")
        print("=" * 80)
        print("\n📝 Planning Commands:")
        print("  • Type your travel request naturally")
        print("  • Example: 'Paris for 2, June 1-7, $2000, love museums'")
        print("\n🔄 Modification Commands:")
        print("  1. modify - Refine your current trip")
        print("  2. budget - Change your budget")
        print("  3. destination - Change destination")
        print("  4. dates - Change travel dates")
        print("  5. preferences - Update your interests")
        print("\n📊 Information Commands:")
        print("  6. more - See more attractions")
        print("  7. tips - Get budget-saving tips")
        print("\n💾 Other Commands:")
        print("  8. new - Start planning a new trip")
        print("  9. save - Save itinerary to file")
        print("  10. exit - Exit the program")
        print("\n💡 You can also type natural requests:")
        print("  • 'increase budget to $3000'")
        print("  • 'change to Tokyo'")
        print("  • 'add more cultural activities'")

    def run_interactive_session(self):
        """Main interactive conversation loop"""
        self.welcome_message()

        # Get initial request
        user_request = self.get_initial_request()

        if not user_request or user_request.lower() in ['exit', 'quit']:
            print("\n👋 Goodbye! Happy travels!")
            return

        # Main conversation loop
        while True:
            # Handle initial or new request
            if user_request:
                print("\n⏳ Planning your trip... (this may take a few seconds)")

                try:
                    self.current_state = run_travel_planning(user_request)

                    # Track costs
                    if self.current_state.get('final_itinerary'):
                        # Estimate cost based on token counts (rough)
                        self.session_cost += 0.0004  # Average per request

                    # Display results
                    display_itinerary(self.current_state)

                    # Add to history
                    self.conversation_history.append({
                        'request': user_request,
                        'timestamp': datetime.now().isoformat(),
                        'status': self.current_state.get('status')
                    })

                except Exception as e:
                    print(f"\n❌ Error planning trip: {e}")
                    print("Please try again with a different request.")

            # Show menu and get next action
            self.show_menu()
            user_input = input().strip()

            if not user_input:
                continue

            action = self.handle_user_input(user_input)

            if action == 'exit':
                print("\n" + "=" * 80)
                print("SESSION SUMMARY")
                print("=" * 80)
                print(f"\nTrips planned: {len(self.conversation_history)}")
                print(f"Estimated session cost: ${self.session_cost:.4f}")
                print("\n👋 Thank you for using Travel Planning AI!")
                print("   Safe travels! ✈️🌍")
                print("=" * 80)
                break

            elif action == 'help':
                self.show_help()
                user_request = None

            elif action == 'new':
                print("\n✨ Starting new trip planning...")
                user_request = self.get_initial_request()

            elif action == 'budget':
                user_request = self.modify_budget()

            elif action == 'destination':
                user_request = self.modify_destination()

            elif action == 'dates':
                user_request = self.modify_dates()

            elif action == 'preferences':
                user_request = self.modify_preferences()

            elif action == 'more_attractions':
                self.show_more_attractions()
                user_request = None

            elif action == 'tips':
                self.show_budget_tips()
                user_request = None

            elif action == 'save':
                self.save_current_itinerary()
                user_request = None

            elif action == 'modify':
                print("\n🔄 What would you like to modify?")
                print("   (e.g., 'increase budget', 'change to Tokyo', 'add beach activities')")
                print("\nModification: ", end="")
                modification = input().strip()
                if modification:
                    user_request = f"Modify my trip: {modification}. " + self.create_modified_request()
                else:
                    user_request = None

            elif action == 'natural_modify':
                # User typed a natural modification
                if self.current_state and self.current_state.get('user_input'):
                    # Combine with current state
                    base_request = self.create_modified_request()
                    user_request = f"{user_input}. Based on: {base_request}"
                else:
                    # Treat as new request
                    user_request = user_input

            else:
                user_request = None


def main():
    """Entry point for interactive mode"""
    planner = ConversationalTravelPlanner()
    planner.run_interactive_session()


if __name__ == "__main__":
    main()