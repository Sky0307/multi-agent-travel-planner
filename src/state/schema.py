"""State Schema for Travel Planning System using TypedDict"""
from typing import TypedDict, List, Optional


class UserInput(TypedDict):
    """User travel requirements"""
    destination: str
    start_date: str
    end_date: str
    budget: float
    travelers: int
    preferences: List[str]


class BudgetBreakdown(TypedDict):
    """Budget allocation breakdown"""
    total: float
    accommodation: float
    food: float
    activities: float
    transport: float
    remaining: float


class Attraction(TypedDict):
    """Individual attraction details"""
    name: str
    type: str
    rating: float
    hours: float
    cost_usd: float


class ResearchResults(TypedDict):
    """Results from destination research"""
    attractions: List[Attraction]
    local_info: str


class DailySchedule(TypedDict):
    """Daily itinerary item"""
    day: int
    activities: List[str]
    estimated_cost: float


class FinalItinerary(TypedDict):
    """Complete travel itinerary"""
    summary: str
    daily_schedule: List[DailySchedule]
    total_cost: float
    recommendations: List[str]


class TravelState(TypedDict):
    """
    Main state object that flows through the LangGraph workflow.
    All agents read from and write to this shared state.
    """
    user_input: Optional[UserInput]
    budget_breakdown: Optional[BudgetBreakdown]
    research_results: Optional[ResearchResults]
    final_itinerary: Optional[FinalItinerary]
    # For tracking errors and status
    error: Optional[str]
    status: str  # 'parsing', 'budgeting', 'researching', 'compiling', 'complete', 'error'