"""
Business logic services for the chatbot.
"""
import json
import time
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from models import ChatLog, Transaction, Analytics
from nlp_engine import NLPEngine
from query_executor import QueryExecutor
from schemas import ChatResponse


class ChatbotService:
    """Main service for chatbot operations."""
    
    def __init__(self):
        """Initialize chatbot service."""
        self.nlp_engine = NLPEngine()
        self.query_executor = QueryExecutor()
    
    def process_query(self, query: str, user_id: Optional[str] = None, db: Optional[Session] = None) -> ChatResponse:
        """
        Process user query and return response.
        All queries are processed as database queries.
        
        Args:
            query: User's natural language query
            user_id: Optional user ID
            db: Database session
            
        Returns:
            ChatResponse object
        """
        start_time = time.time()
        success = True
        error_message = None
        sql_query = None
        result_data = None
        response_text = "I'm sorry, I couldn't process your query."
        intent = "unknown"
        entities = {}
        result_type = "text"
        chart_type = None
        
        try:
            # Parse query to extract intent and entities
            intent, entities = self.nlp_engine.parse_query(query)
            
            # Generate SQL
            sql_query = self.nlp_engine.generate_sql(intent, entities)
            
            # Execute query
            results, execution_time = self.query_executor.execute_query(sql_query)
            
            # Format response
            formatted = self.query_executor.format_response(results, intent)
            response_text = formatted.get("response_text", response_text)
            result_data = formatted.get("result_data", [])
            result_type = formatted.get("result_type", "text")
            chart_type = formatted.get("chart_type")
            
            execution_time = time.time() - start_time
        
        except Exception as e:
            success = False
            error_message = str(e)
            execution_time = time.time() - start_time
            response_text = f"I couldn't process your database query: {str(e)}. Please try rephrasing it."
        
        # Log interaction
        if db:
            try:
                chat_log = ChatLog(
                    user_query=query,
                    intent=intent,
                    entities=json.dumps(entities),
                    generated_sql=sql_query,
                    sql_result=json.dumps(result_data) if result_data else None,
                    response_text=response_text,
                    execution_time=execution_time,
                    success=success,
                    error_message=error_message
                )
                db.add(chat_log)
                db.commit()
            except Exception as e:
                print(f"Logging error: {e}")
                if db:
                    db.rollback()
        
        return ChatResponse(
            response_text=response_text,
            sql_query=sql_query,
            result_data=result_data,
            result_type=result_type,
            chart_type=chart_type,
            intent=intent,
            entities=entities,
            execution_time=execution_time,
            success=success,
            error_message=error_message
        )

    
class AnalyticsService:
    """Service for analytics and metrics."""
    
    def get_analytics(self, db: Session, days: int = 30) -> Dict[str, Any]:
        """
        Get analytics for the last N days.
        
        Args:
            db: Database session
            days: Number of days to analyze
            
        Returns:
            Analytics dictionary
        """
        since = datetime.now() - timedelta(days=days)
        
        logs = db.query(ChatLog).filter(ChatLog.created_at >= since).all()
        
        total_queries = len(logs)
        successful_queries = sum(1 for log in logs if log.success)
        failed_queries = total_queries - successful_queries
        
        avg_response_time = 0.0
        if logs:
            avg_response_time = sum(log.execution_time for log in logs) / len(logs)
        
        # Get top intents
        intent_counts = {}
        for log in logs:
            intent = log.intent or "unknown"
            intent_counts[intent] = intent_counts.get(intent, 0) + 1
        
        top_intents = [
            {"intent": intent, "count": count}
            for intent, count in sorted(intent_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        ]
        
        return {
            "total_queries": total_queries,
            "successful_queries": successful_queries,
            "failed_queries": failed_queries,
            "avg_response_time": round(avg_response_time, 3),
            "unique_users": 1,  # Simplified
            "top_intents": top_intents
        }


class BusinessMetricsService:
    """Service for calculating business metrics and ROI."""
    
    def calculate_metrics(self, db: Session) -> Dict[str, Any]:
        """
        Calculate business metrics for ROI analysis.
        
        Args:
            db: Database session
            
        Returns:
            Business metrics dictionary
        """
        # Estimated costs (can be configured)
        initial_investment = 150000.0  # $150k initial development
        monthly_operating_cost = 5000.0  # $5k/month operations
        annual_operating_cost = monthly_operating_cost * 12
        
        # Get usage metrics
        analytics = AnalyticsService()
        analytics_data = analytics.get_analytics(db, days=30)
        queries_per_month = analytics_data.get("total_queries", 0)
        
        # Revenue projections (SaaS model)
        # Assuming $0.10 per query for enterprise customers
        cost_per_query = 0.10
        estimated_customers = 10  # Enterprise customers
        queries_per_customer_per_month = queries_per_month / max(estimated_customers, 1)
        
        monthly_revenue = estimated_customers * queries_per_customer_per_month * cost_per_query
        annual_revenue = monthly_revenue * 12
        
        # Calculate breakeven
        net_annual_profit = annual_revenue - annual_operating_cost
        breakeven_months = initial_investment / max(net_annual_profit, 1) * 12 if net_annual_profit > 0 else 999
        
        # Calculate ROI
        roi_percentage = ((annual_revenue - annual_operating_cost - initial_investment) / initial_investment * 100) if initial_investment > 0 else 0
        payback_period_months = initial_investment / max(monthly_revenue - monthly_operating_cost, 1) if (monthly_revenue - monthly_operating_cost) > 0 else 999
        
        # Productivity gains (estimated time savings per query)
        time_saved_per_query = 5.0  # minutes
        productivity_gains = queries_per_month * time_saved_per_query * 50.0 / 60.0  # $50/hour rate
        
        return {
            "initial_investment": initial_investment,
            "annual_operating_cost": annual_operating_cost,
            "annual_revenue": annual_revenue,
            "breakeven_months": round(breakeven_months, 1),
            "roi_percentage": round(roi_percentage, 2),
            "payback_period_months": round(payback_period_months, 1),
            "queries_per_month": queries_per_month,
            "cost_per_query": round(cost_per_query, 2),
            "productivity_gains": round(productivity_gains, 2)
        }

