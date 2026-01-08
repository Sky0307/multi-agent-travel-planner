# Quick Start Guide - Travel Planning Multi-Agent System

## Prerequisites

- Python 3.8+ (you have 3.12.5 ✅)
- Virtual environment activated (`.agAI` ✅)
- OpenAI API key (get from https://platform.openai.com/api-keys)

---

## Setup (5 minutes)

### 1. Configure Environment Variables

```bash
cd "/Users/skylee/Downloads/Agentic AI Solutions/Day 4/Workshop 3"

# Copy the example file
cp .env.example .env

# Edit .env and add your API key
# Change: OPENAI_API_KEY=your_openai_api_key_here
# To:     OPENAI_API_KEY=sk-proj-...your-actual-key...
```

### 2. Verify Installation

```bash
# Activate virtual environment (if not already)
cd "/Users/skylee/Downloads/Agentic AI Solutions/"
source .agAI/bin/activate
cd "Day 4/Workshop 3"

# Check dependencies
pip list | grep -E "openai|tiktoken|langgraph|python-dotenv"

# Should show:
# langgraph     1.0.5
# openai        2.14.0
# python-dotenv 1.2.1
# tiktoken      0.12.0
```

---

## Running Tests

### Option 1: Run All Tests

```bash
python tests/test_scenarios.py
```

This will run:
- ✅ Access control tests
- ✅ Error handling tests
- ✅ Token counting tests
- ✅ Low budget scenario ($500)
- ✅ Mid budget scenario ($2000)

### Option 2: Run Individual Tests

```bash
# Test tools and access control (no API key needed)
python tests/test_tools.py

# Test agents structure (no API key needed)
python tests/test_agents.py

# Test workflow structure (no API key needed)
python tests/test_workflow.py
```

### Option 3: Run Main Application

```bash
# With custom request
python -m src.main "Paris trip for 2, June 1-7, $2000, culture and museums"

# Or run with default example
python -m src.main
```

---

## Project Structure

```
Workshop 3/
├── src/
│   ├── agents/           # 3 agents (coordinator, budget_analyst, researcher)
│   ├── tools/            # Tools with access control
│   ├── state/            # State schema (TypedDict)
│   ├── data/             # Mock data (6 destinations)
│   ├── workflow.py       # LangGraph orchestration
│   └── main.py          # CLI entry point
├── tests/                # Comprehensive tests
├── .env                 # Your API key (create this!)
├── .env.example         # Template
├── requirements.txt     # Dependencies
├── DEMO_LOG.md         # Annotated demo output
└── task.md             # Implementation plan
```

---

## Expected Output

When you run a travel request, you'll see:

```
🌍 🌍 🌍 ... (header)
TRAVEL PLANNING MULTI-AGENT SYSTEM
🌍 🌍 🌍 ...

============================================================
STEP 1: PARSING USER REQUEST
============================================================
[travel_coordinator] Input: 165 tokens | Output: 89 tokens | Cost: $0.000078
✅ Successfully parsed travel request
   Destination: Paris
   Budget: $2000
   ...

============================================================
STEP 2: ANALYZING BUDGET
============================================================
[budget_analyst] Input: 142 tokens | Output: 76 tokens | Cost: $0.000067
✅ Budget analysis complete
   ...

============================================================
STEP 3: RESEARCHING DESTINATION
============================================================
[destination_researcher] Input: 158 tokens | Output: 134 tokens | Cost: $0.000104
✅ Found 5 attractions
   ...

============================================================
STEP 4: COMPILING FINAL ITINERARY
============================================================
...

✨ ✨ ✨ FINAL TRAVEL ITINERARY ✨ ✨ ✨
📍 Destination: Paris
📅 Dates: 2024-06-01 to 2024-06-07
💰 Budget: $2000 (MID tier)
...
```

Plus a JSON file saved: `itinerary_TIMESTAMP.json`

---

## Cost Tracking

Every LLM call shows:
```
[agent_id] Input: X tokens | Output: Y tokens | Cost: $0.000ABC
```

Expected costs:
- Per session: ~$0.0003-0.0005 (0.03-0.05 cents)
- 20 test runs: ~$0.01 (1 cent)
- Development: < $0.30 total

---

## Troubleshooting

### Error: "OPENAI_API_KEY not set"
**Solution**: Create `.env` file with your API key
```bash
cp .env.example .env
# Edit .env and add your key
```

### Error: "ModuleNotFoundError: No module named 'openai'"
**Solution**: Activate virtual environment and install dependencies
```bash
cd "/Users/skylee/Downloads/Agentic AI Solutions/"
source .agAI/bin/activate
pip install -r "Day 4/Workshop 3/requirements.txt"
```

### Error: "Destination not found"
**Solution**: Use one of the available destinations:
- Paris
- Tokyo
- Bali
- NYC
- Barcelona
- Costa Rica

### Access Denied Errors in Tests
**Expected behavior!** This demonstrates access control working correctly.
- budget_analyst should NOT access search_tool ✅
- destination_researcher should NOT access budget_calculator ✅

---

## Next Steps

1. ✅ **Run tests** to verify everything works
2. ✅ **Try custom requests** with different budgets and destinations
3. ✅ **Check demo log** to see expected output
4. ✅ **Review costs** in console output
5. ✅ **Package for submission** (see task.md Phase 7)

---

## Demo Scenarios to Try

### Budget Travel
```bash
python -m src.main "Bali trip, 1 person, March 15-22, $600, nature and beaches"
```

### Luxury Travel
```bash
python -m src.main "Tokyo for 2, April 1-10, $5000, temples and technology"
```

### Family Trip
```bash
python -m src.main "Costa Rica, 4 travelers, December 20-27, $3000, adventure and nature"
```

---

## Key Features Demonstrated

- ✅ **3 distinct agents** with specialized roles
- ✅ **Tool access control** enforced with decorators
- ✅ **LangGraph orchestration** with StateGraph
- ✅ **Cost optimization** (< $0.001 per session)
- ✅ **Token counting** with real-time tracking
- ✅ **Error handling** with graceful fallbacks
- ✅ **State management** across agent workflow

---

## Support

For issues or questions:
1. Check DEMO_LOG.md for expected output
2. Review task.md for implementation details
3. Run individual test files to isolate issues
4. Verify .env file has correct API key format

**Happy Travel Planning! 🌍✈️**