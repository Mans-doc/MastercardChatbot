"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class ChatRequest(BaseModel):
    """Request schema for chat endpoint."""
    query: str
    user_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """Response schema for chat endpoint."""
    response_text: str
    sql_query: Optional[str] = None
    result_data: Optional[List[Dict[str, Any]]] = None
    result_type: str  # "text", "table", "chart"
    chart_type: Optional[str] = None  # "bar", "line", "pie", etc.
    intent: str
    entities: Dict[str, Any]
    execution_time: float
    success: bool
    error_message: Optional[str] = None


class AnalyticsResponse(BaseModel):
    """Analytics response schema."""
    total_queries: int
    successful_queries: int
    failed_queries: int
    avg_response_time: float
    unique_users: int
    top_intents: List[Dict[str, Any]]


class BusinessMetrics(BaseModel):
    """Business metrics for ROI analysis."""
    initial_investment: float
    annual_operating_cost: float
    annual_revenue: float
    breakeven_months: float
    roi_percentage: float
    payback_period_months: float
    queries_per_month: int
    cost_per_query: float
    productivity_gains: float

