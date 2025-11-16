"""
Database models for Mastercard Chatbot.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class Transaction(Base):
    """Transaction model for storing transaction data."""
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, unique=True, index=True)
    merchant_id = Column(String, index=True)
    merchant_name = Column(String)
    cid = Column(String, index=True)  # Card ID
    amount = Column(Float)
    currency = Column(String, default="USD")
    country = Column(String, index=True)
    status = Column(String)  # approved, declined
    transaction_date = Column(DateTime(timezone=True), index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Merchant(Base):
    """Merchant model."""
    __tablename__ = "merchants"
    
    id = Column(Integer, primary_key=True, index=True)
    merchant_id = Column(String, unique=True, index=True)
    merchant_name = Column(String, index=True)
    country = Column(String, index=True)
    category = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ChatLog(Base):
    """Chat interaction logs for audit and improvement."""
    __tablename__ = "chat_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_query = Column(Text)
    intent = Column(String)
    entities = Column(Text)  # JSON string
    generated_sql = Column(Text)
    sql_result = Column(Text)  # JSON string
    response_text = Column(Text)
    execution_time = Column(Float)  # in seconds
    success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Analytics(Base):
    """Analytics and metrics tracking."""
    __tablename__ = "analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime(timezone=True), index=True)
    total_queries = Column(Integer, default=0)
    successful_queries = Column(Integer, default=0)
    failed_queries = Column(Integer, default=0)
    avg_response_time = Column(Float, default=0.0)
    unique_users = Column(Integer, default=0)

