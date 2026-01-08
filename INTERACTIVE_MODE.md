# Interactive Conversational Mode - User Guide

## Overview

The Travel Planning AI now supports **interactive conversational mode**, allowing you to have a multi-turn conversation to refine and perfect your travel plans!

## Launch Interactive Mode

```bash
# Activate environment
cd "/Users/skylee/Downloads/Agentic AI Solutions/"
source .agAI/bin/activate
cd "Day 4/Workshop 3"

# Launch interactive mode
python -m src.main -i
```

Or directly:
```bash
python -m src.interactive
```

---

## Features

### 📝 Guided Input Prompts
- **Option 1**: Enter complete free-form request
- **Option 2**: Step-by-step guided prompts for each field
- **Smart Defaults**: Budget defaults to $500, travelers to 1
- **Required Fields**: System prompts for travel dates until provided
- **Available Destinations**: Shows list of available destinations

### 🔄 Multi-Turn Conversations
- Plan a trip, then refine it based on the results
- Make multiple adjustments without starting over
- Maintain context across the conversation

### 💰 Budget Adjustments
- Increase or decrease budget
- See how recommendations change with different budgets
- Get tier-specific suggestions (budget/mid/luxury)

### 📍 Destination Changes
- Switch to a different destination
- Keep your dates and preferences
- Compare options side-by-side

### 🎯 Preference Refinement
- Add new interests
- Change focus (e.g., more culture, less adventure)
- Get personalized recommendations

### 🔍 Exploration
- See more attractions beyond top 5
- Get detailed budget tips
- Access additional information

### 💾 Session Management
- Save itineraries at any point
- Track session costs
- View conversation history

---

## Example Interactive Session

### Using Guided Prompts (NEW!)
```
📝 PLAN YOUR TRIP

You can either:
1. Enter a complete request (e.g., "Paris for 2, June 1-7, $2000, love museums")
2. Press ENTER to use guided prompts

Your request (or press ENTER): [Press ENTER]

--------------------------------------------------------------------------------
Let's plan your trip step by step:
--------------------------------------------------------------------------------

📍 Where do you want to go?
   Available: Paris, Tokyo, Bali, NYC, Barcelona, Costa Rica
   Destination: Bali

📅 When are you traveling?
   Start date (YYYY-MM-DD): 2024-03-15
   End date (YYYY-MM-DD): 2024-03-22

💰 What's your budget?
   Budget in USD (press ENTER for default $500): [Press ENTER]
   ℹ️  Using default budget: $500

👥 How many travelers?
   Number of travelers (press ENTER for default 1): [Press ENTER]
   ℹ️  Using default: 1 traveler

🎯 What are your interests? (optional)
   Examples: culture, food, nature, adventure, beaches, museums
   Your interests (comma-separated, or press ENTER to skip): nature, beaches

--------------------------------------------------------------------------------
✅ Trip details captured:
   📍 Destination: Bali
   📅 Dates: 2024-03-15 to 2024-03-22
   💰 Budget: $500
   👥 Travelers: 1
   🎯 Interests: nature, beaches
--------------------------------------------------------------------------------

⏳ Planning your trip... (this may take a few seconds)
```

### Initial Request
```
Your request: Bali for 1 person, March 15-22, $800, love nature and beaches

⏳ Planning your trip... (this may take a few seconds)

[System shows full itinerary]

WHAT WOULD YOU LIKE TO DO?

1. 🔄 Modify this trip
2. 💰 Change budget
3. 📍 Change destination
...

Your choice: 2

💰 Current budget: $800
New budget (USD): $1200

[System replans with new budget and shows updated itinerary]
```

### Natural Language Modifications
```
Your choice: increase budget and add cultural activities

[System understands and updates the trip]

[Shows new itinerary with cultural attractions added]
```

### Exploring More Options
```
Your choice: 6

🔍 ADDITIONAL ATTRACTIONS
1. Mount Batur Sunrise Trek
   Type: nature | Rating: 4.8★ | Cost: $50
   Spectacular sunrise hike with panoramic volcano views

2. Nusa Penida Day Trip
   Type: island | Rating: 4.8★ | Cost: $60
   Paradise island with stunning cliffs and crystal waters
...
```

---

## Available Commands

### Menu Options (1-10)
1. **Modify trip** - General modifications
2. **Change budget** - Adjust budget amount
3. **Change destination** - Pick new destination
4. **Change dates** - Update travel dates
5. **Add/change preferences** - Update interests
6. **See more attractions** - View additional options
7. **Get budget tips** - Detailed money-saving advice
8. **Start new trip** - Plan a different trip
9. **Save itinerary** - Export to JSON file
10. **Exit** - End session with summary

### Natural Language Commands
You can also type natural requests:
- `"increase budget to $3000"`
- `"change to Tokyo"`
- `"add more museums"`
- `"make it more budget-friendly"`
- `"show me beach activities"`

### Shortcut Commands
- `help` or `?` - Show help
- `exit` or `quit` - Exit
- `new` - Start new trip
- `save` - Save current itinerary

---

## Example Conversation Flows

### Flow 1: Budget Optimization
```
1. Start: "Paris, 2 people, June 1-7, $1500, museums"
   → System: "Budget tight, recommended tier: budget"

2. User: "2" (change budget)
   → Input: "$2500"
   → System: "Budget comfortable, recommended tier: mid"

3. User: "7" (get tips)
   → System shows detailed budget breakdown and tips

4. User: "9" (save)
   → Itinerary saved to file
```

### Flow 2: Destination Comparison
```
1. Start: "Beach vacation, 1 person, 7 days, $1000"
   → System suggests Bali

2. User: "3" (change destination)
   → Input: "Costa Rica"
   → System replans for Costa Rica

3. User: "6" (more attractions)
   → Shows adventure activities

4. User: "back to Bali with more adventure activities"
   → System switches back to Bali with adventure focus
```

### Flow 3: Preference Refinement
```
1. Start: "Tokyo, 2 people, 5 days, $3000"
   → System shows general attractions

2. User: "5" (change preferences)
   → Input: "temples, traditional culture, tea ceremony"
   → System refocuses on cultural experiences

3. User: "add some modern technology experiences"
   → System adds tech attractions while keeping cultural focus
```

---

## Session Summary

At the end of each session:
```
================================================================================
SESSION SUMMARY
================================================================================

Trips planned: 3
Estimated session cost: $0.0012

👋 Thank you for using Travel Planning AI!
   Safe travels! ✈️🌍
================================================================================
```

---

## Tips for Best Results

### 1. **Be Specific in Initial Request**
Good: "Paris for 2, June 1-7, $2000, love art museums and fine dining"
Less ideal: "Paris trip"

### 2. **Use Natural Language for Modifications**
The system understands:
- "Make it cheaper"
- "Add more adventure"
- "Focus on food experiences"
- "Remove expensive activities"

### 3. **Explore Before Finalizing**
- Use "6" to see more attractions
- Use "7" to get budget optimization tips
- Compare different budget levels

### 4. **Save Your Favorite Options**
Save multiple versions:
- Budget version
- Mid-tier version
- Luxury version

### 5. **Ask for Help**
Type `help` anytime to see all available commands

---

## Comparison: One-Shot vs Interactive

### One-Shot Mode
```bash
# Single request, single response
python -m src.main "Paris trip for 2, $2000"
# → Shows itinerary and exits
```

**Best for:**
- Quick one-time planning
- Automated/scripted use
- When requirements are clear

### Interactive Mode
```bash
# Conversational, multiple refinements
python -m src.main -i
# → Continuous conversation until you exit
```

**Best for:**
- Exploring options
- Refining requirements
- Comparing alternatives
- Learning about destinations

---

## Cost Tracking

Interactive mode shows session costs:
- Each trip plan: ~$0.0003-0.0005
- Modifications: ~$0.0003-0.0005 each
- Information queries (more, tips): $0 (no LLM calls)

**Example session cost:**
- 1 initial plan: $0.0004
- 2 modifications: $0.0008
- Total: **$0.0012** (~0.1 cents)

---

## Troubleshooting

### Issue: "No itinerary to modify"
**Solution:** Plan a trip first before trying modifications

### Issue: System doesn't understand modification
**Solution:** Be more specific or use menu options (1-10)

### Issue: Want to start completely over
**Solution:** Use command "8" or type "new"

### Issue: Accidentally closed terminal
**Solution:** Previous itineraries are saved as JSON files with timestamps

---

## Advanced Usage

### Chaining Multiple Modifications
```
1. Start with base trip
2. Modify budget → See new tier
3. Add preferences → See new activities
4. Change dates → See seasonal differences
5. Save final version
```

### A/B Testing
```
1. Plan trip A
2. Save to file
3. Type "new"
4. Plan trip B (different destination/budget)
5. Save to file
6. Compare JSON files
```

### Budget Optimization Loop
```
1. Start with ideal trip
2. If over budget → reduce budget
3. See lower tier recommendations
4. Add preference "free activities"
5. Review until budget fits
```

---

## Keyboard Shortcuts

- `Ctrl+C` - Cancel current operation
- `Ctrl+D` - Exit (Unix/Mac)
- Enter (empty) - Show menu again

---

## Future Enhancements (Planned)

- [ ] Voice input support
- [ ] Multi-destination trip planning
- [ ] Share itineraries with friends
- [ ] Export to PDF/calendar
- [ ] Integration with booking sites
- [ ] Weather forecasts
- [ ] Real-time pricing

---

## Feedback

Found a bug or have a suggestion?
The system is designed to be conversational and helpful - let us know how we can improve!

**Happy Interactive Planning! 🌍✈️💬**