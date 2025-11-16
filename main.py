"""
FastAPI backend for Mastercard Chatbot.
"""
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from database import get_db, init_db
from schemas import ChatRequest, ChatResponse, AnalyticsResponse, BusinessMetrics
from services import ChatbotService, AnalyticsService, BusinessMetricsService

app = FastAPI(
    title="Mastercard Chatbot API",
    description="NLP-powered chatbot for transaction data queries",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
chatbot_service = ChatbotService()
analytics_service = AnalyticsService()
business_metrics_service = BusinessMetricsService()


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    try:
        init_db()
        print("Database initialized successfully")
    except Exception as e:
        print(f"Database initialization error: {e}")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Mastercard Chatbot API",
        "version": "1.0.0",
        "endpoints": {
            "/chat": "POST - Send chat query",
            "/analytics": "GET - Get analytics",
            "/business-metrics": "GET - Get business metrics",
            "/health": "GET - Health check"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Process chat query and return response.
    
    Example request:
    {
        "query": "Total transactions for S1lk Pay in Q1 2024",
        "user_id": "user123"
    }
    """
    try:
        response = chatbot_service.process_query(
            query=request.query,
            user_id=request.user_id,
            db=db
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(days: int = 30, db: Session = Depends(get_db)):
    """
    Get analytics for the last N days.
    
    Args:
        days: Number of days to analyze (default: 30)
    """
    try:
        analytics = analytics_service.get_analytics(db, days=days)
        return AnalyticsResponse(**analytics)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/business-metrics", response_model=BusinessMetrics)
async def get_business_metrics(db: Session = Depends(get_db)):
    """
    Get business metrics and ROI analysis.
    """
    try:
        metrics = business_metrics_service.calculate_metrics(db)
        return BusinessMetrics(**metrics)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

