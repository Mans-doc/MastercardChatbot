"""
Quick test script for API endpoints.
"""
import requests
import json

API_URL = "http://localhost:8000"


def test_chat(query: str):
    """Test chat endpoint."""
    print(f"\n📝 Testing query: {query}")
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={"query": query, "user_id": "test_user"}
        )
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Success!")
        print(f"   Intent: {data.get('intent')}")
        print(f"   Response: {data.get('response_text', '')[:100]}...")
        print(f"   Execution Time: {data.get('execution_time', 0):.3f}s")
        print(f"   SQL: {data.get('sql_query', '')[:100]}...")
        
        return data
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def test_analytics():
    """Test analytics endpoint."""
    print("\n📊 Testing analytics...")
    try:
        response = requests.get(f"{API_URL}/analytics?days=30")
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Success!")
        print(f"   Total Queries: {data.get('total_queries', 0)}")
        print(f"   Success Rate: {data.get('successful_queries', 0)}/{data.get('total_queries', 1)}")
        print(f"   Avg Response Time: {data.get('avg_response_time', 0):.3f}s")
        
        return data
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def test_business_metrics():
    """Test business metrics endpoint."""
    print("\n💰 Testing business metrics...")
    try:
        response = requests.get(f"{API_URL}/business-metrics")
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Success!")
        print(f"   Initial Investment: ${data.get('initial_investment', 0):,.0f}")
        print(f"   Annual Revenue: ${data.get('annual_revenue', 0):,.0f}")
        print(f"   ROI: {data.get('roi_percentage', 0):.2f}%")
        print(f"   Breakeven: {data.get('breakeven_months', 0):.1f} months")
        
        return data
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def test_health():
    """Test health check."""
    print("\n🏥 Testing health check...")
    try:
        response = requests.get(f"{API_URL}/health")
        response.raise_for_status()
        data = response.json()
        
        print(f"✅ Status: {data.get('status')}")
        return data
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def main():
    """Run all tests."""
    print("🧪 Testing Mastercard Chatbot API")
    print("=" * 50)
    
    # Health check
    if not test_health():
        print("\n❌ API is not available. Make sure backend is running!")
        return
    
    # Example queries
    test_queries = [
        "Total transactions for S1lk Pay in Q1 2024",
        "Top 5 merchants by revenue in Kazakhstan last year",
        "Decline rate for CID 12345 in October",
        "Revenue for October 2024",
    ]
    
    for query in test_queries:
        test_chat(query)
    
    # Analytics
    test_analytics()
    
    # Business metrics
    test_business_metrics()
    
    print("\n" + "=" * 50)
    print("✅ All tests completed!")


if __name__ == "__main__":
    main()

