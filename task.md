# Travel Planning Committee - Multi-Agent AI System
## Project Task Breakdown

---

## 1. PROJECT OVERVIEW

### Goal
Build a multi-agent AI system that plans travel itineraries based on user preferences and budget constraints. The system will use multiple specialized agents working together to research, plan, and optimize travel arrangements.

### Success Criteria
- Minimum 3 distinct agents with different roles
- Agent coordination mechanism implemented
- At least 1 tool/function with access control
- State management for information flow
- Complete working demo with cost optimization

---

## 2. COST OPTIMIZATION STRATEGY (PRIMARY FOCUS)

### LLM Selection
- **Primary Model**: `gpt-4o-mini` ONLY
  - Variable temperature support (set to 0.3 for deterministic responses)
  - Cost: $0.150 per 1M input tokens, $0.600 per 1M output tokens
  - Estimated cost per session: $0.0008 USD (0.08 cents)
  - Estimated total development cost: < $0.30 USD
  - Best balance of cost, quality, and predictability

- **DO NOT use gpt-5-nano**:
  - Requires temperature: 1 (less deterministic, unpredictable outputs)
  - May require multiple iterations, negating cost savings
  - Not suitable for academic demonstration requiring consistency

### Token Optimization Strategies
1. **Concise System Prompts**: Keep agent personas short and focused (100-150 tokens max)
2. **Minimal Context**: Only pass essential information between agents
3. **Structured Outputs**: Use JSON for agent responses to reduce verbosity
4. **Prompt Caching**: Reuse static system prompts (OpenAI prompt caching when available)
5. **Parallel Execution**: Run Budget Analyst + Researcher simultaneously (saves sequential overhead)
6. **Single-shot Planning**: Avoid multi-turn conversations where possible
7. **Token Counting**: Monitor usage with tiktoken library for real-time cost tracking

### Framework Selection
- **Recommended**: LangGraph (Python)
  - Open source, no additional costs
  - Better control over agent execution flow
  - Efficient state management
  - Lower overhead than CrewAI

- **Alternative**: CrewAI (if preferred)
  - Simpler setup but potentially more token usage
  - Built-in agent coordination

---

## 3. SYSTEM ARCHITECTURE

### Architecture Pattern
**Orchestrator Pattern** (most cost-efficient)
- Central coordinator routes tasks to specialized agents
- Reduces unnecessary agent-to-agent communication
- Better token usage control than peer-to-peer

### Agent Design (Minimum 3 Agents)

#### Agent 1: Travel Coordinator (Orchestrator)
- **Role**: Main interface, task decomposition, final itinerary assembly
- **Responsibilities**:
  - Parse user requirements (destination, dates, budget, preferences)
  - Delegate tasks to specialist agents
  - Aggregate responses and create final itinerary
  - Handle user queries and modifications
- **Tools Access**: All tools (read access)
- **Token Budget**: Medium (handles user interaction)

#### Agent 2: Budget Analyst
- **Role**: Financial planning and cost optimization
- **Responsibilities**:
  - Calculate total budget allocation
  - Find cost-effective options (flights, hotels, activities)
  - Compare prices and suggest alternatives
  - Track spending against budget
- **Tools Access**: Price comparison tool, budget calculator
- **Token Budget**: Low (returns structured numerical data)

#### Agent 3: Destination Researcher
- **Role**: Research attractions, activities, and logistics
- **Responsibilities**:
  - Research destination highlights and attractions
  - Suggest activities based on preferences
  - Provide local information (weather, customs, safety)
  - Recommend optimal visit times
- **Tools Access**: Search tool, knowledge base
- **Token Budget**: Medium (provides descriptive content)

#### Optional Agent 4: Itinerary Optimizer (if budget allows)
- **Role**: Schedule optimization and logistics
- **Responsibilities**:
  - Optimize daily schedules
  - Minimize travel time between locations
  - Balance activities with rest time
- **Tools Access**: Routing tool, time calculator
- **Token Budget**: Low (algorithmic optimization)

---

## 4. TOOL IMPLEMENTATION

### Tool Access Control Pattern (CRITICAL FOR DEMO)

Implement explicit access control using a decorator pattern:

```python
from functools import wraps
from typing import List, Callable

class ToolAccessControl:
    def __init__(self, tool_name: str, allowed_agents: List[str]):
        self.tool_name = tool_name
        self.allowed_agents = allowed_agents

    def __call__(self, func: Callable):
        @wraps(func)
        def wrapper(agent_id: str, *args, **kwargs):
            if agent_id not in self.allowed_agents:
                raise PermissionError(
                    f"Agent '{agent_id}' denied access to '{self.tool_name}'. "
                    f"Allowed agents: {', '.join(self.allowed_agents)}"
                )
            return func(*args, **kwargs)
        return wrapper
```

This makes access control demonstrable in the demo log.

### Tool 1: Mock Search API (Required)
**Purpose**: Simulate web searches for travel information
**Implementation**:
- Static JSON database with sample data
- Returns pre-defined results for common queries
- No actual API calls (zero external costs)
- Data includes: destinations, attractions, sample prices

**Code Example**:
```python
@ToolAccessControl(tool_name="search_tool", allowed_agents=["destination_researcher"])
def search_attractions(query: str, destination: str) -> List[dict]:
    # Load from sample_data.json
    results = load_sample_data(destination)
    return results[:5]  # Return top 5
```

**Access Control**:
- Travel Coordinator: Read-only
- Budget Analyst: No access (uses price data directly)
- Destination Researcher: Full access ✅

### Tool 2: Budget Calculator (Required)
**Purpose**: Calculate and track budget allocation
**Implementation**:
- Simple Python functions (no LLM calls)
- Breakdown: accommodation (35%), food (25%), activities (25%), transport (15%)
- Returns structured JSON

**Code Example**:
```python
@ToolAccessControl(tool_name="budget_calculator", allowed_agents=["budget_analyst"])
def calculate_budget_breakdown(total_budget: float) -> dict:
    return {
        "accommodation": total_budget * 0.35,
        "food": total_budget * 0.25,
        "activities": total_budget * 0.25,
        "transport": total_budget * 0.15
    }
```

**Access Control**:
- Travel Coordinator: Read-only
- Budget Analyst: Full access ✅
- Destination Researcher: No access

### Tool 3: Price Comparison (Optional)
**Purpose**: Compare options and find best value
**Implementation**:
- Static database of sample prices
- Simple sorting/filtering logic

**Access Control**:
- Budget Analyst: Full access ✅

---

## 5. STATE MANAGEMENT

### Shared State Structure
```python
{
  "user_input": {
    "destination": str,
    "dates": {"start": str, "end": str},
    "budget": float,
    "travelers": int,
    "preferences": [str]
  },
  "budget_breakdown": {
    "total": float,
    "accommodation": float,
    "food": float,
    "activities": float,
    "transport": float,
    "remaining": float
  },
  "research_results": {
    "attractions": [dict],
    "activities": [dict],
    "local_info": dict
  },
  "final_itinerary": {
    "summary": str,
    "daily_schedule": [dict],
    "total_cost": float,
    "recommendations": [str]
  }
}
```

### State Management Approach
- **Framework**: LangGraph StateGraph
- **Storage**: In-memory dictionary (no database costs)
- **Flow**: Linear with conditional branches
- **Persistence**: Optional file export for demo log

---

## 6. DETAILED IMPLEMENTATION STEPS

### Phase 1: Setup & Configuration (1-2 hours)
**Step 1.1**: Initialize Python project
- Create virtual environment
- Install dependencies: `langgraph`, `openai`, `python-dotenv`
- Setup `.env` file with `OPENAI_API_KEY`

**Step 1.2**: Create project structure
```
project/
├── README.md
├── .env
├── requirements.txt
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── coordinator.py
│   │   ├── budget_analyst.py
│   │   └── researcher.py
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── search_tool.py
│   │   └── budget_tool.py
│   ├── state/
│   │   ├── __init__.py
│   │   └── schema.py
│   └── data/
│       └── sample_data.json
├── tests/
│   └── test_agents.py
└── demo_log.txt
```

### Phase 2: Data Preparation (15 mins) - SIMPLIFIED FOR 4.5 HOUR TARGET
**Step 2.1**: Create streamlined sample data file
- **5-6 sample destinations**: Paris, Tokyo, Bali, NYC, Barcelona, Costa Rica
- **8-10 attractions per destination** with ratings and estimated visit duration
- **3 price tiers** per item: budget, mid-range, luxury (removed upscale to save time)
- **Mock pricing data**: flights, hotels, activities, food
- **Minimal info**: season recommendations only (skip local tips to save time)

**Example Data Structure**:
```json
{
  "Paris": {
    "attractions": [
      {"name": "Eiffel Tower", "type": "landmark", "rating": 4.8, "hours": 2, "cost_usd": 20},
      ...
    ],
    "hotels": {
      "budget": {"price_per_night": 60, "rating": 3.5},
      "mid": {"price_per_night": 150, "rating": 4.2},
      "upscale": {"price_per_night": 300, "rating": 4.7},
      "luxury": {"price_per_night": 600, "rating": 4.9}
    },
    "season_info": "Best: Apr-Oct, Avoid: Jan-Feb (cold)",
    "avg_meal_cost": {"budget": 15, "mid": 35, "upscale": 70}
  }
}
```

**Step 2.2**: Define state schema
- Create TypedDict for type safety
- Define state transitions
- Document state flow

### Phase 3: Tool Development (1 hour)
**Step 3.1**: Implement Mock Search API
- Load sample data from JSON
- Simple keyword matching
- Return top 5 results

**Step 3.2**: Implement Budget Calculator
- Budget breakdown function
- Allocation calculator
- Remaining budget tracker

**Step 3.3**: Implement access control
- Tool permission decorator
- Agent ID verification

### Phase 4: Agent Implementation (90 mins)
**Step 4.1**: Create Travel Coordinator Agent
- **Optimized System Prompt** (< 150 tokens):
```
You are a travel coordinator.
Parse travel requests and extract: destination, dates, budget, travelers, preferences.
Return structured JSON only.
Keep responses under 150 tokens.
```
- Input: User query
- Output: JSON with parsed fields
- Max tokens: 400 per call
- Temperature: 0.3

**Step 4.2**: Create Budget Analyst Agent
- **Optimized System Prompt** (< 100 tokens):
```
You are a budget analyst.
Allocate budget: accommodation 35%, food 25%, activities 25%, transport 15%.
Return JSON only with breakdown and recommendations.
```
- Input: Total budget, destination
- Output: JSON budget breakdown
- Max tokens: 250 per call
- Temperature: 0.3

**Step 4.3**: Create Destination Researcher Agent
- **Optimized System Prompt** (< 120 tokens):
```
You are a destination researcher.
Suggest top 5 attractions with: name, type, rating, estimated hours.
Return JSON only. Be concise.
```
- Input: Destination, preferences
- Output: JSON array of top 5 attractions
- Max tokens: 350 per call
- Temperature: 0.3

**Step 4.4**: Implement Token Counting (NEW)
```python
import tiktoken

def count_tokens(text: str, model: str = "gpt-4o-mini") -> int:
    encoding = tiktoken.encoding_for_model(model)
    return len(encoding.encode(text))

# In each agent call:
input_tokens = count_tokens(prompt)
output_tokens = count_tokens(response)
cost = (input_tokens * 0.15 + output_tokens * 0.60) / 1_000_000
print(f"Agent: {agent_id} | In: {input_tokens} | Out: {output_tokens} | Cost: ${cost:.6f}")
```

### Phase 5: Orchestration with LangGraph (2 hours)
**Step 5.1**: Define workflow graph
```python
# Pseudo-code
START → Parse Input → Budget Analysis → Research → Compile Itinerary → END
                              ↓              ↓
                         (parallel if budget allows)
```

**Step 5.2**: Implement nodes
- Each node calls one agent
- Pass minimal context
- Update shared state

**Step 5.3**: Implement routing logic
- Conditional edges based on budget/complexity
- Skip optional agents if budget is tight

### Phase 6: Integration & Testing (1-2 hours)
**Step 6.1**: Create main entry point
- CLI interface for demo
- Accept user input
- Display formatted output

**Step 6.2**: Test scenarios
- Low budget trip ($500)
- Medium budget trip ($2000)
- High budget trip ($5000)
- Different destinations

**Step 6.3**: Debug and optimize
- Monitor token usage per run
- Optimize prompts to reduce tokens
- Verify tool access control

### Phase 7: Documentation (1 hour)
**Step 7.1**: Write README.md
- Project overview
- Setup instructions
- Usage examples
- Architecture diagram (ASCII art or simple)
- Cost analysis

**Step 7.2**: Generate demo log
- Run 2-3 example scenarios
- Save conversation logs
- Add annotations for key interactions
- Highlight agent coordination and tool usage

**Step 7.3**: Prepare submission
- Test fresh installation
- Zip project (exclude venv, __pycache__, node_modules)
- Verify README clarity

---

## 7. IMPLEMENTATION CHECKLIST

### Core Requirements (Must-Have)
- [ ] 3+ agents with distinct roles ✅
  - Travel Coordinator (orchestrator)
  - Budget Analyst (financial planning)
  - Destination Researcher (content provider)
- [ ] Orchestrator coordination mechanism ✅
- [ ] 1+ tool with explicit access control ✅
  - Search tool (Researcher only)
  - Budget calculator (Budget Analyst only)
- [ ] Shared state management (LangGraph StateGraph) ✅
- [ ] Information flow between agents ✅
- [ ] Conversation history/context handling ✅

### Cost Optimization (Critical)
- [ ] Using gpt-4o-mini ONLY (NOT gpt-5-nano)
- [ ] Temperature set to 0.3 for all agents
- [ ] Concise system prompts (<150 tokens each)
- [ ] Token limits set on all LLM calls (max 400 per agent)
- [ ] Token counting implemented (tiktoken)
- [ ] Mock data instead of real API calls
- [ ] Minimal context passing between agents
- [ ] Parallel execution (Budget + Research)
- [ ] JSON-only responses from agents

### Implementation Quality (4.5 Hour Target)
- [ ] Tool access control decorator pattern implemented
- [ ] Error handling for 3 scenarios (access denied, malformed output, missing destination)
- [ ] TypedDict state schema defined
- [ ] Agent IDs verified in tool calls
- [ ] Graceful fallbacks for LLM failures

### Deliverables (Submission)
- [ ] Complete project code
- [ ] README.md with:
  - Project overview
  - Setup instructions
  - Architecture diagram (ASCII)
  - Cost analysis
  - Usage examples
- [ ] Demo log with annotations showing:
  - Agent coordination
  - Tool usage
  - Access control in action
  - Final itinerary output
- [ ] requirements.txt (langgraph, openai, tiktoken, python-dotenv)
- [ ] .env.example file
- [ ] Zipped package (exclude venv, __pycache__)

### Optional Enhancements (If Time Allows)
- [ ] Unit tests for agents
- [ ] Multiple test scenarios (3+ destinations)
- [ ] 4th agent (Itinerary Optimizer)
- [ ] Web UI (not required)
- [ ] Real API integration (not recommended)

---

## 8. ESTIMATED TOKEN USAGE (Per Trip Planning Session)

### Optimized Estimate (gpt-4o-mini with improvements)
**Agent Breakdown**:
- Travel Coordinator: ~150 input + 120 output = 270 tokens
- Budget Analyst: ~120 input + 80 output = 200 tokens
- Destination Researcher: ~140 input + 140 output = 280 tokens
- System prompts: ~370 tokens (static, can be cached)
- **Total per session**: ~1,120 tokens (down from 2,300!)

### Cost Calculation (gpt-4o-mini rates)
- Input: $0.150 / 1M tokens
- Output: $0.600 / 1M tokens
- **Cost per session**: ~$0.0008 USD (0.08 cents)
- **20 demo runs**: ~$0.016 USD (1.6 cents)
- **Total development + testing**: < $0.30 USD

### Token Breakdown Example:
```
Session 1 (Paris trip, $2000 budget):
- Coordinator: 270 tokens → $0.000162
- Budget Analyst: 200 tokens → $0.000120
- Researcher: 280 tokens → $0.000168
- Total: 750 tokens → $0.00045
```

### Why This is Ultra-Low Cost:
1. Optimized prompts (< 150 tokens each)
2. JSON-only responses (eliminates verbose text)
3. Parallel execution (Budget + Research simultaneous)
4. Mock data (no external API costs)
5. Temperature 0.3 (fewer retries needed)

---

## 9. RISK MITIGATION & ERROR HANDLING

### Technical Risks
1. **API Rate Limits**: Implement retry logic with exponential backoff
2. **Token Overruns**: Set hard max_tokens limits on all calls
3. **Poor LLM Outputs**: Use structured output parsing, fallback to defaults
4. **Tool Failures**: Graceful error handling, return mock data

### Cost Risks
1. **Unexpected Token Usage**: Log all API calls, monitor costs
2. **Development Overruns**: Use local testing with cached responses
3. **API Costs During Testing**: Create unit tests that mock LLM calls

### Error Scenarios to Handle (SIMPLIFIED FOR 4.5 HOUR TARGET)

**1. Tool Access Denied (Demonstrates Access Control)** - CRITICAL
```python
try:
    result = search_attractions("budget_analyst", "Paris")
except PermissionError as e:
    print(f"ACCESS DENIED: {e}")
    # Log this in demo to show access control working
```

**2. Malformed LLM Output** - IMPORTANT
```python
try:
    data = json.loads(llm_response)
except json.JSONDecodeError:
    # Fallback to mock structured data
    data = get_default_response(agent_id)
    print(f"Warning: Using fallback data for {agent_id}")
```

**3. Missing Destination in Database** - USEFUL
```python
if destination not in sample_data:
    return {
        "error": "Destination not found",
        "available_destinations": list(sample_data.keys())
    }
```

**Note**: Budget insufficient and invalid date range scenarios are optional - implement only if time permits.

---

## 10. TIMELINE ESTIMATE

### 🎯 TARGET: 4.5 HOURS (Balanced Approach)
- **Phase 1 - Setup**: 15 mins (minimal setup, use templates)
- **Phase 2 - Data Prep**: 15 mins (5-6 destinations, 8-10 attractions each)
- **Phase 3 - Tools**: 25 mins (2 tools only: search + budget calculator)
- **Phase 4 - Agents**: 75 mins (3 agents, simplified prompts)
- **Phase 5 - LangGraph**: 60 mins (basic linear workflow, minimal branching)
- **Phase 6 - Testing**: 30 mins (2 scenarios only: $500 and $2000 budgets)
- **Phase 7 - Documentation**: 30 mins (concise README, 1 demo log)
- **Total: ~4.5 hours** ✅

### Alternative Timelines (For Reference)

**Optimized (5.5 hours)** - More polish:
- Same as above + 1 hour for additional testing & documentation refinement

**Absolute Minimum (4 hours)** - Risky:
- Cut testing to 20 mins (1 scenario only)
- Cut documentation to 20 mins (bare minimum README)
- Skip error handling examples

**With Buffer (6 hours)** - Safest:
- 4.5 hour plan + 1.5 hours debugging buffer

### Key Simplifications for 4.5 Hour Target:
1. **5-6 destinations** (not 8-10) - saves 15 mins
2. **3 price tiers** (not 4) - saves 10 mins
3. **2 test scenarios** (not 3-4) - saves 20 mins
4. **Skip 3rd tool** (price comparison optional) - saves 15 mins
5. **Basic error handling** (3 scenarios instead of 5) - saves 15 mins
6. **1 demo log** (not 2-3) - saves 20 mins
7. **Simplified LangGraph** (no conditional routing) - saves 15 mins

---

## 11. SUCCESS METRICS

### Functional Success
- System successfully plans a trip from user input
- All 3 agents execute their roles
- Tool access control works correctly
- State is maintained throughout execution
- Output is coherent and follows budget constraints

### Cost Success
- Total cost per demo run < $0.01
- All development/testing costs < $1.00
- Token usage within predicted range
- No unexpected API charges

---

## 12. NEXT STEPS (4.5 HOUR IMPLEMENTATION)

1. ✅ **Review complete**: Plan reviewed and approved by llm-architect agent
2. ✅ **Scope adjusted**: Plan optimized for 4.5 hour target
3. **Phase 1** (15 mins): Minimal setup - venv, dependencies, project structure
4. **Phase 2** (15 mins): Create streamlined mock data (5-6 destinations, 8-10 attractions each)
5. **Phase 3** (25 mins): Implement 2 tools with access control decorators
6. **Phase 4** (75 mins): Build 3 agents with ultra-short prompts + token counting
7. **Phase 5** (60 mins): Configure basic LangGraph workflow (linear flow)
8. **Phase 6** (30 mins): Test 2 scenarios ($500, $2000 budgets)
9. **Phase 7** (30 mins): Write concise README + 1 demo log
10. **Final**: Package and submit (zip excluding venv)

---

## NOTES & FINAL RECOMMENDATIONS

### Plan Approval Summary
- **Status**: ✅ Plan reviewed and approved by llm-architect
- **Verdict**: Architecture is sound and viable for cost-optimized implementation
- **Key Strengths**: Orchestrator pattern, gpt-4o-mini selection, mock data approach

### Cost Optimization (PRIMARY FOCUS)
- **Total estimated cost**: < $0.30 for entire development + testing
- **Per session cost**: $0.0008 (less than 1 cent!)
- **Framework**: LangGraph (open source, no additional costs)
- **Mock data only**: Zero external API costs
- **Model**: gpt-4o-mini ONLY (DO NOT use gpt-5-nano)
- **Temperature**: 0.3 for deterministic, cost-effective responses
- **Token optimization**: ~1,120 tokens per session (51% reduction!)

### Implementation Timeline (UPDATED FOR 4.5 HOUR TARGET)
- **🎯 TARGET**: 4.5 hours (balanced, achievable)
- **Optimized**: 5.5 hours (more polish)
- **With buffer**: 6 hours (safest, includes debugging time)
- **Absolute minimum**: 4 hours (risky, skip error handling)

### Critical Success Factors
1. Use explicit tool access control (decorator pattern)
2. Implement token counting from day 1
3. Keep system prompts under 150 tokens
4. Use JSON-only responses
5. Run Budget + Research in parallel
6. Mock all data (no real APIs)

### What Makes This Plan Cost-Effective
1. **Orchestrator pattern**: Minimizes agent-to-agent communication
2. **gpt-4o-mini**: Best cost/quality ratio ($0.15/$0.60 per 1M tokens)
3. **Short prompts**: < 150 tokens each (vs typical 500+)
4. **JSON responses**: No verbose explanations
5. **Parallel execution**: Budget + Research run simultaneously
6. **Mock data**: Zero external costs
7. **Temperature 0.3**: Fewer retries needed

### Risks Mitigated
- ✅ LLM model selection clarified (gpt-4o-mini only)
- ✅ Tool access control made explicit
- ✅ Token counting implemented
- ✅ Error handling defined (3 core scenarios for 4.5 hour target)
- ✅ Mock data scope optimized (5-6 destinations, 8-10 attractions each)
- ✅ Timeline optimized (4.5 hours target, achievable and balanced)

### Final Architecture
```
User Input
    ↓
[Travel Coordinator] ← Orchestrator (parses input)
    ↓
    ├──→ [Budget Analyst] (calculates budget) ──┐
    │                                            ↓
    └──→ [Destination Researcher] (finds attractions) → [Compile Itinerary]
                                                            ↓
                                                       Final Output
```

### All Requirements Met
- ✅ 3 agents with distinct roles
- ✅ Orchestrator coordination
- ✅ Tool access control (explicit decorator)
- ✅ State management (LangGraph)
- ✅ Information flow between agents
- ✅ Conversation history handling
- ✅ Cost optimized (<$0.30 total)

Ready to implement! 🚀