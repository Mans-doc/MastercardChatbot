"""
Streamlit frontend for Mastercard Chatbot.
"""
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from typing import Dict, Any, Optional


# Configuration
API_URL = "http://localhost:8000"

# Page config
st.set_page_config(
    page_title="Mastercard Chatbot",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #FF6B00;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #FF6B00;
        color: white;
        font-weight: bold;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .user-message {
        background-color: #E3F2FD;
        text-align: right;
    }
    .bot-message {
        background-color: #F5F5F5;
    }
    /* Скрыть кнопку Deploy и меню Streamlit */
    .stDeployButton {
        display: none;
    }
    #MainMenu {
        visibility: hidden;
    }
    footer {
        visibility: hidden;
    }
    header {
        visibility: hidden;
    }
    
    /* Контейнер для бегущего человечка */
    .running-man-container {
        position: fixed !important;
        top: 20px !important;
        left: 0 !important;
        width: 200px !important;
        height: 80px !important;
        overflow: visible !important;
        z-index: 9999 !important;
        pointer-events: none !important;
    }
    
    /* Динамичная анимация бега - человечек бежит вперед */
    @keyframes dynamicRun {
        0% { 
            transform: translateX(0) translateY(0) rotate(0deg) scale(1);
        }
        10% { 
            transform: translateX(15px) translateY(-5px) rotate(-8deg) scale(1.1);
        }
        20% { 
            transform: translateX(30px) translateY(0) rotate(0deg) scale(1);
        }
        30% { 
            transform: translateX(45px) translateY(-5px) rotate(8deg) scale(1.1);
        }
        40% { 
            transform: translateX(60px) translateY(0) rotate(0deg) scale(1);
        }
        50% { 
            transform: translateX(75px) translateY(-5px) rotate(-8deg) scale(1.1);
        }
        60% { 
            transform: translateX(90px) translateY(0) rotate(0deg) scale(1);
        }
        70% { 
            transform: translateX(105px) translateY(-5px) rotate(8deg) scale(1.1);
        }
        80% { 
            transform: translateX(120px) translateY(0) rotate(0deg) scale(1);
        }
        90% { 
            transform: translateX(135px) translateY(-5px) rotate(-8deg) scale(1.1);
        }
        100% { 
            transform: translateX(150px) translateY(0) rotate(0deg) scale(1);
        }
    }
    
    /* Анимация бега туда-сюда для непрерывного движения */
    @keyframes runBackAndForth {
        0% { 
            transform: translateX(0) translateY(0) rotate(0deg) scale(1);
        }
        12.5% { 
            transform: translateX(20px) translateY(-8px) rotate(-12deg) scale(1.15);
        }
        25% { 
            transform: translateX(40px) translateY(0) rotate(0deg) scale(1);
        }
        37.5% { 
            transform: translateX(60px) translateY(-8px) rotate(12deg) scale(1.15);
        }
        50% { 
            transform: translateX(80px) translateY(0) rotate(0deg) scale(1);
        }
        62.5% { 
            transform: translateX(60px) translateY(-8px) rotate(-12deg) scale(1.15);
        }
        75% { 
            transform: translateX(40px) translateY(0) rotate(0deg) scale(1);
        }
        87.5% { 
            transform: translateX(20px) translateY(-8px) rotate(12deg) scale(1.15);
        }
        100% { 
            transform: translateX(0) translateY(0) rotate(0deg) scale(1);
        }
    }
    
    .running-man {
        position: relative;
        font-size: 3rem;
        animation: runBackAndForth 1.2s infinite ease-in-out;
        filter: drop-shadow(2px 2px 4px rgba(0,0,0,0.3));
        will-change: transform;
    }
    
    /* Стилизация спиннера с бегущим человечком */
    .stSpinner > div {
        display: flex;
        align-items: center;
        justify-content: center;
    }
    
    .stSpinner > div > div {
        border: none !important;
        width: auto !important;
        height: auto !important;
    }
    
    /* Анимация для эмодзи в спиннере */
    @keyframes bounce {
        0%, 100% { transform: translateY(0) rotate(0deg); }
        25% { transform: translateY(-10px) rotate(-5deg); }
        50% { transform: translateY(0) rotate(0deg); }
        75% { transform: translateY(-10px) rotate(5deg); }
    }
    
    .spinner-emoji {
        font-size: 2rem;
        animation: bounce 0.6s infinite;
        display: inline-block;
    }
    </style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "api_url" not in st.session_state:
        st.session_state.api_url = API_URL
    if "is_loading" not in st.session_state:
        st.session_state.is_loading = False





def send_chat_query(query: str) -> Optional[Dict[str, Any]]:
    """Send query to API and return response."""
    try:
        response = requests.post(
            f"{st.session_state.api_url}/chat",
            json={"query": query, "user_id": "streamlit_user"}
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {e}")
        return None


def display_response(response: Dict[str, Any]):
    """Display chatbot response with formatting."""
    # Display text response
    st.markdown(f"**Bot:** {response.get('response_text', 'No response')}")
    
    # Display SQL query (collapsible)
    if response.get('sql_query'):
        with st.expander("View SQL Query"):
            st.code(response['sql_query'], language='sql')
    
    # Display data based on result type
    result_type = response.get('result_type', 'text')
    result_data = response.get('result_data', [])
    
    if result_type == "table" and result_data:
        df = pd.DataFrame(result_data)
        st.dataframe(df, use_container_width=True)
        
        # Display chart if applicable
        chart_type = response.get('chart_type')
        if chart_type and len(result_data) > 0:
            display_chart(df, chart_type, response.get('intent'))
    
    # Display metadata
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Intent", response.get('intent', 'unknown'))
    with col2:
        st.metric("Execution Time", f"{response.get('execution_time', 0):.3f}s")
    with col3:
        status = "✅ Success" if response.get('success') else "❌ Failed"
        st.metric("Status", status)
    
    if response.get('error_message'):
        st.error(f"Error: {response['error_message']}")


def display_chart(df: pd.DataFrame, chart_type: str, intent: str):
    """Display chart based on chart type and intent."""
    st.subheader("📊 Visualization")
    
    try:
        if chart_type == "bar":
            if intent == "top_merchants_by_revenue":
                if 'merchant_name' in df.columns and 'total_revenue' in df.columns:
                    fig = px.bar(
                        df,
                        x='merchant_name',
                        y='total_revenue',
                        title='Top Merchants by Revenue',
                        labels={'merchant_name': 'Merchant', 'total_revenue': 'Revenue ($)'}
                    )
                    fig.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
            
            elif intent == "top_countries":
                if 'country' in df.columns and 'total_revenue' in df.columns:
                    fig = px.bar(
                        df,
                        x='country',
                        y='total_revenue',
                        title='Top Countries by Revenue',
                        labels={'country': 'Country', 'total_revenue': 'Revenue ($)'}
                    )
                    fig.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
            
            elif intent == "transactions_by_currency":
                if 'currency' in df.columns and 'total_amount' in df.columns:
                    fig = px.bar(
                        df,
                        x='currency',
                        y='total_amount',
                        title='Transactions by Currency',
                        labels={'currency': 'Currency', 'total_amount': 'Total Amount ($)'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            elif intent == "monthly_statistics":
                if 'year' in df.columns and 'month' in df.columns and 'monthly_revenue' in df.columns:
                    df['period'] = df.apply(lambda row: f"{int(row['month'])}/{int(row['year'])}", axis=1)
                    fig = px.bar(
                        df,
                        x='period',
                        y='monthly_revenue',
                        title='Monthly Revenue',
                        labels={'period': 'Month/Year', 'monthly_revenue': 'Revenue ($)'}
                    )
                    fig.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
            
            elif intent in ["average_transaction", "revenue", "transactions_by_merchant", "merchant_statistics"]:
                # Общий bar chart для числовых данных
                numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
                if len(numeric_cols) > 0:
                    fig = px.bar(
                        df,
                        x=df.columns[0],
                        y=numeric_cols[0],
                        title=f'{intent.replace("_", " ").title()}',
                        labels={df.columns[0]: df.columns[0].replace("_", " ").title(), 
                               numeric_cols[0]: numeric_cols[0].replace("_", " ").title()}
                    )
                    fig.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
        
        elif chart_type == "pie":
            if intent == "decline_rate":
                if 'declined_transactions' in df.columns and 'total_transactions' in df.columns:
                    data = df.iloc[0]
                    approved = data['total_transactions'] - data['declined_transactions']
                    declined = data['declined_transactions']
                    
                    fig = px.pie(
                        values=[approved, declined],
                        names=['Approved', 'Declined'],
                        title='Transaction Status Distribution'
                    )
                    st.plotly_chart(fig, use_container_width=True)
            
            elif intent == "transaction_status":
                if 'status' in df.columns and 'count' in df.columns:
                    fig = px.pie(
                        df,
                        values='count',
                        names='status',
                        title='Transaction Status Breakdown'
                    )
                    st.plotly_chart(fig, use_container_width=True)
        
        elif chart_type == "line":
            if intent == "daily_statistics":
                if 'date' in df.columns and 'daily_revenue' in df.columns:
                    fig = px.line(
                        df,
                        x='date',
                        y='daily_revenue',
                        title='Daily Revenue Trend',
                        labels={'date': 'Date', 'daily_revenue': 'Revenue ($)'}
                    )
                    fig.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
            else:
                # Общий line chart
                if len(df.columns) >= 2:
                    fig = px.line(df, x=df.columns[0], y=df.columns[1], 
                                title=f'{intent.replace("_", " ").title()}')
                    st.plotly_chart(fig, use_container_width=True)
    
    except Exception as e:
        st.warning(f"Could not generate chart: {e}")


def display_analytics():
    """Display analytics dashboard."""
    try:
        response = requests.get(f"{st.session_state.api_url}/analytics?days=30")
        response.raise_for_status()
        analytics = response.json()
        
        st.subheader("📈 Analytics Dashboard")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Queries", analytics.get('total_queries', 0))
        with col2:
            st.metric("Success Rate", 
                     f"{analytics.get('successful_queries', 0) / max(analytics.get('total_queries', 1), 1) * 100:.1f}%")
        with col3:
            st.metric("Avg Response Time", f"{analytics.get('avg_response_time', 0):.3f}s")
        with col4:
            st.metric("Failed Queries", analytics.get('failed_queries', 0))
        
        # Top intents
        top_intents = analytics.get('top_intents', [])
        if top_intents:
            st.subheader("Top Intents")
            intents_df = pd.DataFrame(top_intents)
            fig = px.bar(intents_df, x='intent', y='count', title='Intent Distribution')
            st.plotly_chart(fig, use_container_width=True)
    
    except Exception as e:
        st.error(f"Error loading analytics: {e}")


def display_business_metrics():
    """Display business metrics and ROI analysis."""
    try:
        response = requests.get(f"{st.session_state.api_url}/business-metrics")
        response.raise_for_status()
        metrics = response.json()
        
        st.subheader("💰 Business Impact & Financial Forecast")
        
        # Key Metrics
        st.markdown("### Key Financial Metrics")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Initial Investment", f"${metrics.get('initial_investment', 0):,.0f}")
            st.metric("Annual Operating Cost", f"${metrics.get('annual_operating_cost', 0):,.0f}")
        with col2:
            st.metric("Annual Revenue", f"${metrics.get('annual_revenue', 0):,.0f}")
            st.metric("ROI", f"{metrics.get('roi_percentage', 0):.2f}%")
        with col3:
            st.metric("Breakeven (Months)", f"{metrics.get('breakeven_months', 0):.1f}")
            st.metric("Payback Period (Months)", f"{metrics.get('payback_period_months', 0):.1f}")
        
        # Usage Metrics
        st.markdown("### Usage Metrics")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Queries per Month", f"{metrics.get('queries_per_month', 0):,}")
        with col2:
            st.metric("Cost per Query", f"${metrics.get('cost_per_query', 0):.2f}")
        with col3:
            st.metric("Productivity Gains (Monthly)", f"${metrics.get('productivity_gains', 0):,.2f}")
        
        # Financial Forecast Chart
        st.markdown("### 3-Year Financial Forecast")
        
        years = [1, 2, 3]
        revenue_projection = [metrics.get('annual_revenue', 0) * year for year in years]
        cost_projection = [
            metrics.get('initial_investment', 0) + (metrics.get('annual_operating_cost', 0) * year)
            for year in years
        ]
        profit_projection = [rev - cost for rev, cost in zip(revenue_projection, cost_projection)]
        
        forecast_df = pd.DataFrame({
            'Year': years,
            'Revenue': revenue_projection,
            'Total Cost': cost_projection,
            'Net Profit': profit_projection
        })
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=years, y=revenue_projection, name='Revenue', mode='lines+markers'))
        fig.add_trace(go.Scatter(x=years, y=cost_projection, name='Total Cost', mode='lines+markers'))
        fig.add_trace(go.Scatter(x=years, y=profit_projection, name='Net Profit', mode='lines+markers'))
        fig.update_layout(
            title='3-Year Financial Forecast',
            xaxis_title='Year',
            yaxis_title='Amount ($)',
            hovermode='x unified'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    except Exception as e:
        st.error(f"Error loading business metrics: {e}")


def main():
    """Main Streamlit application."""
    init_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">💳 Mastercard Chatbot</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        st.session_state.api_url = st.text_input("API URL", value=st.session_state.api_url)
        
        st.header("📋 Example Queries")
        example_queries = [
            "Total transactions for S1lk Pay in Q1 2024",
            "Top 5 merchants by revenue in Kazakhstan last year",
            "Decline rate for CID 12345 in October",
            "Revenue for October 2024",
            "Total transactions in Kazakhstan",
            "Average transaction amount in October",
            "Transaction status breakdown for last month",
            "Top 10 countries by revenue",
            "Daily statistics for last 30 days",
            "Monthly revenue comparison",
            "All transactions for S1lk Pay",
            "Transactions in USD",
            "Merchant statistics for Kazakhstan"
        ]
        
        for idx, query in enumerate(example_queries):
            if st.button(query, key=f"example_{idx}_{hash(query)}"):
                st.session_state.selected_example = query
        
        st.markdown("---")
        if st.button("📊 View Analytics"):
            st.session_state.page = "analytics"
        if st.button("💰 Business Metrics"):
            st.session_state.page = "business"
        if st.button("💬 Chat"):
            st.session_state.page = "chat"
    
    # Page routing
    if "page" not in st.session_state:
        st.session_state.page = "chat"
    
    if st.session_state.page == "analytics":
        display_analytics()
    
    elif st.session_state.page == "business":
        display_business_metrics()
    
    else:  # Chat page
        st.subheader("💬 Chat Interface")
        
        # Display chat history
        if st.session_state.chat_history:
            st.markdown("### Chat History")
            for entry in st.session_state.chat_history:
                with st.expander(f"Query: {entry['query'][:50]}...", expanded=False):
                    st.markdown(f"**You:** {entry['query']}")
                    st.markdown(f"**Bot:** {entry['response']}")
                    if entry.get('sql'):
                        st.code(entry['sql'], language='sql')
        
        # Query input
        query = st.text_input(
            "Enter your query:",
            value=st.session_state.get('selected_example', ''),
            key="query_input"
        )
        
        # Clear selected example after using it
        if 'selected_example' in st.session_state:
            del st.session_state.selected_example
        
        col1, col2 = st.columns([1, 5])
        with col1:
            submit = st.button("Send", type="primary")
        with col2:
            if st.button("Clear History"):
                st.session_state.chat_history = []
                st.rerun()
        
        # Process query
        if submit and query:
            # Показываем бегущего человечка во время загрузки
            show_running_man()
            with st.spinner("🏃 Processing your query..."):
                response = send_chat_query(query)
            
            if response:
                # Add to history
                st.session_state.chat_history.append({
                    'query': query,
                    'response': response.get('response_text', ''),
                    'sql': response.get('sql_query', '')
                })
                
                # Display response
                st.markdown("---")
                display_response(response)
                
                # Rerun to update history
                st.rerun()


if __name__ == "__main__":
    main()

