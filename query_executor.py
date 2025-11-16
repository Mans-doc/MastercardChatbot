"""
SQL query executor for database queries.
"""
import json
import time
from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import SessionLocal
from models import ChatLog
import pandas as pd


class QueryExecutor:
    """Execute SQL queries and return formatted results."""
    
    def __init__(self):
        """Initialize query executor."""
        self.db: Optional[Session] = None
    
    def execute_query(self, sql_query: str) -> Tuple[List[Dict[str, Any]], float]:
        """
        Execute SQL query and return results.
        
        Args:
            sql_query: SQL query string
            
        Returns:
            Tuple of (results, execution_time)
        """
        start_time = time.time()
        results = []
        
        try:
            db = SessionLocal()
            result = db.execute(text(sql_query))
            
            # Convert results to list of dicts
            columns = result.keys()
            rows = result.fetchall()
            
            results = [dict(zip(columns, row)) for row in rows]
            
            execution_time = time.time() - start_time
            
            db.close()
            
            return results, execution_time
        
        except Exception as e:
            execution_time = time.time() - start_time
            print(f"Query execution error: {e}")
            raise e
    
    def format_response(self, results: List[Dict[str, Any]], intent: str) -> Dict[str, Any]:
        """
        Format query results based on intent.
        
        Args:
            results: Query results
            intent: Detected intent
            
        Returns:
            Formatted response dictionary
        """
        if not results:
            return {
                "response_text": "I couldn't find any data matching your query. Please try adjusting your search criteria or rephrasing your question. I'm here to help! 😊",
                "result_type": "text",
                "result_data": []
            }
        
        # Determine result type based on intent
        if intent in ["top_merchants_by_revenue"]:
            return {
                "response_text": self._format_top_merchants(results),
                "result_type": "table",
                "result_data": results,
                "chart_type": "bar"
            }
        elif intent == "decline_rate":
            return {
                "response_text": self._format_decline_rate(results),
                "result_type": "table",
                "result_data": results,
                "chart_type": "pie"
            }
        elif intent == "total_transactions":
            return {
                "response_text": self._format_total_transactions(results),
                "result_type": "text",
                "result_data": results
            }
        elif intent == "revenue":
            return {
                "response_text": self._format_revenue(results),
                "result_type": "table",
                "result_data": results,
                "chart_type": "bar"
            }
        elif intent == "average_transaction":
            return {
                "response_text": self._format_average_transaction(results),
                "result_type": "table",
                "result_data": results,
                "chart_type": "bar"
            }
        elif intent == "transaction_status":
            return {
                "response_text": self._format_transaction_status(results),
                "result_type": "table",
                "result_data": results,
                "chart_type": "pie"
            }
        elif intent == "transactions_by_currency":
            return {
                "response_text": self._format_transactions_by_currency(results),
                "result_type": "table",
                "result_data": results,
                "chart_type": "bar"
            }
        elif intent == "transactions_by_merchant":
            return {
                "response_text": self._format_transactions_by_merchant(results),
                "result_type": "table",
                "result_data": results,
                "chart_type": "bar"
            }
        elif intent == "top_countries":
            return {
                "response_text": self._format_top_countries(results),
                "result_type": "table",
                "result_data": results,
                "chart_type": "bar"
            }
        elif intent == "daily_statistics":
            return {
                "response_text": self._format_daily_statistics(results),
                "result_type": "table",
                "result_data": results,
                "chart_type": "line"
            }
        elif intent == "monthly_statistics":
            return {
                "response_text": self._format_monthly_statistics(results),
                "result_type": "table",
                "result_data": results,
                "chart_type": "bar"
            }
        elif intent == "merchant_statistics":
            return {
                "response_text": self._format_merchant_statistics(results),
                "result_type": "table",
                "result_data": results,
                "chart_type": "bar"
            }
        else:
            return {
                "response_text": self._format_generic(results),
                "result_type": "table",
                "result_data": results
            }
    
    def _format_top_merchants(self, results: List[Dict[str, Any]]) -> str:
        """Format top merchants response in a natural, conversational way."""
        if not results:
            return "I couldn't find any merchant data matching your criteria. Please try adjusting your query."
        
        response = f"Based on the transaction data, here are the **top {len(results)} merchants** ranked by revenue:\n\n"
        
        for i, merchant in enumerate(results, 1):
            name = merchant.get('merchant_name', 'Unknown')
            revenue = merchant.get('total_revenue', 0)
            count = merchant.get('transaction_count', 0)
            avg = merchant.get('avg_transaction_amount', 0)
            
            response += f"**{i}. {name}**\n"
            response += f"   • Total Revenue: **${revenue:,.2f}**\n"
            response += f"   • Transaction Count: {count:,}\n"
            if avg > 0:
                response += f"   • Average Transaction Value: ${avg:,.2f}\n"
            response += "\n"
        
        total_revenue = sum(m.get('total_revenue', 0) for m in results)
        response += f"The combined revenue for these top merchants is **${total_revenue:,.2f}**.\n"
        
        return response
    
    def _format_decline_rate(self, results: List[Dict[str, Any]]) -> str:
        """Format decline rate response in a natural, conversational way."""
        if not results:
            return "I couldn't find any transaction data to calculate the decline rate. Please check your query parameters."
        
        data = results[0]
        total = data.get('total_transactions', 0)
        declined = data.get('declined_transactions', 0)
        approved = total - declined
        rate = data.get('decline_rate_percent', 0)
        
        response = f"Here's the **decline rate analysis** for your query:\n\n"
        response += f"**Summary:**\n"
        response += f"• Total Transactions: **{total:,}**\n"
        response += f"• Approved Transactions: **{approved:,}** ({100-rate:.1f}%)\n"
        response += f"• Declined Transactions: **{declined:,}** ({rate:.2f}%)\n\n"
        
        # Add interpretation
        if rate < 1:
            response += "That's excellent! The decline rate is very low, indicating healthy transaction processing. ✅\n"
        elif rate < 5:
            response += "The decline rate is within acceptable limits. 📊\n"
        elif rate < 10:
            response += "The decline rate is moderate. You may want to investigate the reasons for declines. ⚠️\n"
        else:
            response += "The decline rate is high. I recommend reviewing the decline reasons and payment processing settings. ⚠️\n"
        
        return response
    
    def _format_total_transactions(self, results: List[Dict[str, Any]]) -> str:
        """Format total transactions response in a natural, conversational way."""
        if not results:
            return "I couldn't find any transactions matching your criteria. Please try adjusting your search parameters."
        
        total = results[0].get('total_transactions', 0)
        
        response = f"The **total number of transactions** matching your query is **{total:,}**.\n\n"
        
        # Add context based on the number
        if total == 0:
            response += "No transactions were found with these criteria."
        elif total < 10:
            response += f"This represents a relatively small number of transactions."
        elif total < 100:
            response += f"This shows a moderate volume of transactions."
        elif total < 1000:
            response += f"This indicates a good volume of transactions."
        else:
            response += f"This demonstrates a high volume of transaction activity."
        
        return response
    
    def _format_revenue(self, results: List[Dict[str, Any]]) -> str:
        """Format revenue response in a natural, conversational way."""
        if not results:
            return "I couldn't find any revenue data matching your query. Please try adjusting your search parameters."
        
        data = results[0]
        revenue = data.get('total_revenue', 0)
        count = data.get('transaction_count', 0)
        avg = data.get('avg_transaction_amount', 0)
        
        response = f"Here's the **revenue summary** for your query:\n\n"
        response += f"**Key Metrics:**\n"
        response += f"• **Total Revenue:** ${revenue:,.2f}\n"
        response += f"• **Number of Transactions:** {count:,}\n"
        
        if avg > 0 and count > 0:
            response += f"• **Average Transaction Value:** ${avg:,.2f}\n\n"
            
            # Add insights
            if avg < 50:
                response += "The average transaction value is relatively low, indicating smaller purchases. 💰\n"
            elif avg < 200:
                response += "The average transaction value is moderate, showing typical purchase patterns. 💳\n"
            elif avg < 500:
                response += "The average transaction value is high, indicating significant purchase amounts. 💎\n"
            else:
                response += "The average transaction value is very high, suggesting premium or bulk transactions. 💎💎\n"
        
            return response
    
    def _format_average_transaction(self, results: List[Dict[str, Any]]) -> str:
        """Format average transaction response."""
        if not results:
            return "I couldn't find any transaction data."
        
        data = results[0]
        avg = data.get('avg_transaction_amount', 0)
        min_amt = data.get('min_transaction_amount', 0)
        max_amt = data.get('max_transaction_amount', 0)
        total = data.get('total_transactions', 0)
        
        response = f"**Average Transaction Analysis:**\n\n"
        response += f"• **Average Amount:** ${avg:,.2f}\n"
        response += f"• **Minimum Amount:** ${min_amt:,.2f}\n"
        response += f"• **Maximum Amount:** ${max_amt:,.2f}\n"
        response += f"• **Total Transactions:** {total:,}\n"
        
        if avg > 0:
            response += f"\nThe average transaction value is ${avg:,.2f}, with transactions ranging from ${min_amt:,.2f} to ${max_amt:,.2f}."
        
        return response
    
    def _format_transaction_status(self, results: List[Dict[str, Any]]) -> str:
        """Format transaction status response."""
        if not results:
            return "I couldn't find any transaction status data."
        
        response = "**Transaction Status Breakdown:**\n\n"
        total = sum(r.get('count', 0) for r in results)
        
        for row in results:
            status = row.get('status', 'unknown')
            count = row.get('count', 0)
            amount = row.get('total_amount', 0)
            percentage = row.get('percentage', 0)
            
            response += f"**{status.title()}:**\n"
            response += f"  • Count: {count:,} ({percentage:.1f}%)\n"
            response += f"  • Total Amount: ${amount:,.2f}\n\n"
        
        return response
    
    def _format_transactions_by_currency(self, results: List[Dict[str, Any]]) -> str:
        """Format transactions by currency response."""
        if not results:
            return "I couldn't find any transaction data by currency."
        
        response = "**Transactions by Currency:**\n\n"
        
        for row in results:
            currency = row.get('currency', 'Unknown')
            count = row.get('transaction_count', 0)
            amount = row.get('total_amount', 0)
            avg = row.get('avg_amount', 0)
            approved = row.get('approved_count', 0)
            
            response += f"**{currency}:**\n"
            response += f"  • Transaction Count: {count:,}\n"
            response += f"  • Total Amount: ${amount:,.2f}\n"
            response += f"  • Average Amount: ${avg:,.2f}\n"
            response += f"  • Approved: {approved:,}\n\n"
        
        return response
    
    def _format_transactions_by_merchant(self, results: List[Dict[str, Any]]) -> str:
        """Format transactions by merchant response."""
        if not results:
            return "I couldn't find any merchant transaction data."
        
        response = f"**Transactions by Merchant:**\n\n"
        
        for i, merchant in enumerate(results, 1):
            name = merchant.get('merchant_name', 'Unknown')
            country = merchant.get('country', '')
            count = merchant.get('transaction_count', 0)
            revenue = merchant.get('total_revenue', 0)
            approved = merchant.get('approved_count', 0)
            declined = merchant.get('declined_count', 0)
            avg = merchant.get('avg_transaction_amount', 0)
            
            response += f"**{i}. {name}**"
            if country:
                response += f" ({country})"
            response += "\n"
            response += f"  • Transactions: {count:,}\n"
            response += f"  • Total Revenue: ${revenue:,.2f}\n"
            response += f"  • Approved: {approved:,}\n"
            response += f"  • Declined: {declined:,}\n"
            if avg > 0:
                response += f"  • Average: ${avg:,.2f}\n"
            response += "\n"
        
        return response
    
    def _format_top_countries(self, results: List[Dict[str, Any]]) -> str:
        """Format top countries response."""
        if not results:
            return "I couldn't find any country data."
        
        response = f"**Top {len(results)} Countries by Revenue:**\n\n"
        
        for i, country in enumerate(results, 1):
            name = country.get('country', 'Unknown')
            count = country.get('transaction_count', 0)
            revenue = country.get('total_revenue', 0)
            avg = country.get('avg_transaction_amount', 0)
            approved = country.get('approved_count', 0)
            
            response += f"**{i}. {name}**\n"
            response += f"  • Total Revenue: **${revenue:,.2f}**\n"
            response += f"  • Transaction Count: {count:,}\n"
            response += f"  • Approved: {approved:,}\n"
            if avg > 0:
                response += f"  • Average Transaction: ${avg:,.2f}\n"
            response += "\n"
        
        return response
    
    def _format_daily_statistics(self, results: List[Dict[str, Any]]) -> str:
        """Format daily statistics response."""
        if not results:
            return "I couldn't find any daily statistics."
        
        response = f"**Daily Statistics (Last {len(results)} days):**\n\n"
        
        total_revenue = sum(r.get('daily_revenue', 0) for r in results)
        total_count = sum(r.get('transaction_count', 0) for r in results)
        
        response += f"**Summary:**\n"
        response += f"• Total Revenue: ${total_revenue:,.2f}\n"
        response += f"• Total Transactions: {total_count:,}\n"
        response += f"• Average Daily Revenue: ${total_revenue / max(len(results), 1):,.2f}\n\n"
        
        response += "**Daily Breakdown:**\n"
        for row in results[:10]:  # Показываем первые 10 дней
            date = row.get('date', '')
            count = row.get('transaction_count', 0)
            revenue = row.get('daily_revenue', 0)
            approved = row.get('approved_count', 0)
            
            response += f"• {date}: {count:,} transactions, ${revenue:,.2f} revenue ({approved:,} approved)\n"
        
        if len(results) > 10:
            response += f"\n... and {len(results) - 10} more days. View the full table below.\n"
        
        return response
    
    def _format_monthly_statistics(self, results: List[Dict[str, Any]]) -> str:
        """Format monthly statistics response."""
        if not results:
            return "I couldn't find any monthly statistics."
        
        response = f"**Monthly Statistics (Last {len(results)} months):**\n\n"
        
        total_revenue = sum(r.get('monthly_revenue', 0) for r in results)
        total_count = sum(r.get('transaction_count', 0) for r in results)
        
        response += f"**Summary:**\n"
        response += f"• Total Revenue: ${total_revenue:,.2f}\n"
        response += f"• Total Transactions: {total_count:,}\n"
        response += f"• Average Monthly Revenue: ${total_revenue / max(len(results), 1):,.2f}\n\n"
        
        response += "**Monthly Breakdown:**\n"
        month_names = ["", "January", "February", "March", "April", "May", "June", 
                      "July", "August", "September", "October", "November", "December"]
        
        for row in results:
            year = row.get('year', 0)
            month = row.get('month', 0)
            count = row.get('transaction_count', 0)
            revenue = row.get('monthly_revenue', 0)
            avg = row.get('avg_transaction_amount', 0)
            approved = row.get('approved_count', 0)
            
            month_name = month_names[month] if 1 <= month <= 12 else f"Month {month}"
            response += f"• {month_name} {year}: {count:,} transactions, ${revenue:,.2f} revenue\n"
        
        return response
    
    def _format_merchant_statistics(self, results: List[Dict[str, Any]]) -> str:
        """Format merchant statistics response."""
        if not results:
            return "I couldn't find any merchant statistics."
        
        response = f"**Merchant Statistics:**\n\n"
        
        for merchant in results:
            name = merchant.get('merchant_name', 'Unknown')
            country = merchant.get('country', '')
            category = merchant.get('category', '')
            count = merchant.get('total_transactions', 0)
            revenue = merchant.get('total_revenue', 0)
            avg = merchant.get('avg_transaction_amount', 0)
            approved = merchant.get('approved_transactions', 0)
            
            response += f"**{name}**"
            if country:
                response += f" ({country})"
            if category:
                response += f" - {category}"
            response += "\n"
            response += f"  • Total Transactions: {count:,}\n"
            response += f"  • Total Revenue: ${revenue:,.2f}\n"
            response += f"  • Approved: {approved:,}\n"
            if avg > 0:
                response += f"  • Average Transaction: ${avg:,.2f}\n"
            response += "\n"
        
        return response
    
    def _format_generic(self, results: List[Dict[str, Any]]) -> str:
        """Format generic response in a natural, conversational way."""
        if not results:
            return "I couldn't find any data matching your query. Please try rephrasing or adjusting your search criteria."
        
        if len(results) == 1:
            # Single row result - format nicely
            data = results[0]
            response = "Here's the data I found:\n\n"
            for key, value in data.items():
                # Format key to be more readable
                formatted_key = key.replace('_', ' ').title()
                if isinstance(value, (int, float)):
                    if 'amount' in key.lower() or 'revenue' in key.lower() or 'price' in key.lower():
                        response += f"• **{formatted_key}:** ${value:,.2f}\n"
                    elif 'rate' in key.lower() or 'percent' in key.lower():
                        response += f"• **{formatted_key}:** {value:.2f}%\n"
                    else:
                        response += f"• **{formatted_key}:** {value:,}\n"
                else:
                    response += f"• **{formatted_key}:** {value}\n"
            return response
        else:
            # Multiple rows
            response = f"I found **{len(results)} results** matching your query.\n\n"
            response += "Here's a summary of the data:\n"
            
            # Show first few results
            preview_count = min(3, len(results))
            for i, row in enumerate(results[:preview_count], 1):
                response += f"\n**Result {i}:**\n"
                for key, value in list(row.items())[:3]:  # Show first 3 fields
                    formatted_key = key.replace('_', ' ').title()
                    if isinstance(value, (int, float)):
                        if 'amount' in key.lower() or 'revenue' in key.lower():
                            response += f"  • {formatted_key}: ${value:,.2f}\n"
                        else:
                            response += f"  • {formatted_key}: {value:,}\n"
                    else:
                        response += f"  • {formatted_key}: {value}\n"
            
            if len(results) > preview_count:
                response += f"\n... and {len(results) - preview_count} more results. View the full table below for complete details.\n"
            
            return response

