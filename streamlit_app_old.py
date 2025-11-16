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
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    * {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    
    /* Hide Streamlit UI elements */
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
    .stApp {
        background: linear-gradient(135deg, #1a202c 0%, #2d3748 50%, #4a5568 100%);
        background-attachment: fixed;
    }
    
    /* Main Header with Professional Gradient */
    .main-header {
        font-size: 3rem;
        font-weight: 700;
        color: #ffffff;
        text-align: center;
        margin-bottom: 0.5rem;
        letter-spacing: -0.01em;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
        animation: fadeInDown 0.8s ease-out;
    }
    
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* Premium Container */
    .main .block-container {
        padding-top: 3rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }
    
    /* Sidebar Styling - Professional */
    .css-1d391kg {
        background: rgba(26, 32, 44, 0.95);
        backdrop-filter: blur(10px);
        box-shadow: 2px 0 20px rgba(0, 0, 0, 0.2);
    }
    
    /* Professional Buttons */
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #2c5282 0%, #2a4365 100%);
        color: white;
        font-weight: 600;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        border: none;
        box-shadow: 0 2px 8px rgba(44, 82, 130, 0.3);
        transition: all 0.2s ease;
        font-size: 0.95rem;
        letter-spacing: 0.01em;
    }
    
    .stButton>button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(44, 82, 130, 0.4);
        background: linear-gradient(135deg, #2a4365 0%, #2c5282 100%);
    }
    
    .stButton>button:active {
        transform: translateY(0);
    }
    
    /* Example Query Buttons - Professional Style */
    .stButton>button[kind="secondary"] {
        background: linear-gradient(135deg, #4a5568 0%, #2d3748 100%);
        box-shadow: 0 2px 6px rgba(45, 55, 72, 0.2);
        margin-bottom: 0.5rem;
        font-size: 0.85rem;
        padding: 0.6rem 1rem;
        color: #e2e8f0;
    }
    
    .stButton>button[kind="secondary"]:hover {
        box-shadow: 0 4px 10px rgba(45, 55, 72, 0.3);
        transform: translateY(-1px);
        background: linear-gradient(135deg, #2d3748 0%, #4a5568 100%);
    }
    
    /* Chat Messages - Premium Cards */
    .chat-message {
        padding: 1.5rem;
        border-radius: 16px;
        margin: 1rem 0;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        animation: slideIn 0.4s ease-out;
        backdrop-filter: blur(10px);
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    .user-message {
        background: linear-gradient(135deg, rgba(44, 82, 130, 0.2) 0%, rgba(42, 67, 101, 0.2) 100%);
        border-left: 4px solid #2c5282;
        text-align: right;
        margin-left: 20%;
        color: #1a202c;
    }
    
    .bot-message {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.98) 0%, rgba(255, 255, 255, 0.95) 100%);
        border-left: 4px solid #2a4365;
        margin-right: 20%;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
        color: #1a202c;
    }
    
    /* Input Fields - Fixed visibility */
    .stTextInput>div>div>input {
        border-radius: 8px;
        border: 2px solid rgba(74, 85, 104, 0.5);
        padding: 0.75rem 1rem;
        font-size: 1rem;
        transition: all 0.2s ease;
        background: #ffffff !important;
        color: #1a202c !important;
    }
    
    .stTextInput>div>div>input::placeholder {
        color: #718096 !important;
        opacity: 0.7;
    }
    
    .stTextInput>div>div>input:focus {
        border-color: #2c5282;
        box-shadow: 0 0 0 3px rgba(44, 82, 130, 0.1);
        background: #ffffff !important;
        color: #1a202c !important;
    }
    
    /* Label styling */
    .stTextInput>label {
        color: #e2e8f0 !important;
        font-weight: 600;
    }
    
    /* Metrics Cards - Professional */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 700;
        color: #2c5282;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 0.9rem;
        font-weight: 600;
        color: #a0aec0;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Expander Styling */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, rgba(44, 82, 130, 0.1) 0%, rgba(42, 67, 101, 0.1) 100%);
        border-radius: 8px;
        padding: 1rem;
        font-weight: 600;
        border: 1px solid rgba(44, 82, 130, 0.2);
        color: #1a202c !important;
    }
    
    /* Expander content */
    [data-testid="stExpander"] {
        color: #1a202c !important;
    }
    
    [data-testid="stExpander"] > div {
        background: rgba(255, 255, 255, 0.98) !important;
        color: #1a202c !important;
    }
    
    [data-testid="stExpander"] p, [data-testid="stExpander"] div, [data-testid="stExpander"] span,
    [data-testid="stExpander"] * {
        color: #1a202c !important;
    }
    
    /* Streamlit markdown in expanders */
    [data-testid="stExpander"] .stMarkdown, [data-testid="stExpander"] .stMarkdown * {
        color: #1a202c !important;
    }
    
    /* Code Blocks */
    .stCodeBlock {
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(102, 126, 234, 0.2);
    }
    
    /* Dataframe Styling */
    .dataframe {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
    }
    
    /* Subheaders - white for main content, dark for cards */
    h2, h3 {
        font-weight: 700;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    
    .main h2, .main h3 {
        color: #ffffff;
    }
    
    .premium-card h2, .premium-card h3, .premium-card h4 {
        color: #1a202c !important;
    }
    
    /* Paragraphs and text - only for main content, not cards */
    .main p, .main div:not(.premium-card):not(.stMarkdown) {
        color: #e2e8f0;
    }
    
    /* Text in premium cards must be dark */
    .premium-card, .premium-card p, .premium-card div, .premium-card span {
        color: #1a202c !important;
    }
    
    /* All text in cards should be dark */
    [data-testid="stExpander"] {
        color: #1a202c !important;
    }
    
    [data-testid="stExpander"] p, [data-testid="stExpander"] div {
        color: #1a202c !important;
    }
    
    /* Divider */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(226, 232, 240, 0.3), transparent);
        margin: 2rem 0;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-color: #2c5282 transparent transparent transparent;
    }
    
    /* Success/Error Messages */
    .stSuccess {
        border-radius: 8px;
        border-left: 4px solid #48bb78;
        box-shadow: 0 2px 10px rgba(72, 187, 120, 0.2);
    }
    
    .stError {
        border-radius: 8px;
        border-left: 4px solid #f56565;
        box-shadow: 0 2px 10px rgba(245, 101, 101, 0.2);
    }
    
    .stWarning {
        border-radius: 8px;
        border-left: 4px solid #ed8936;
        box-shadow: 0 2px 10px rgba(237, 137, 54, 0.2);
    }
    
    /* Sidebar Headers */
    .css-1d391kg h2, .css-1d391kg h3 {
        color: #e2e8f0;
        font-weight: 700;
        margin-top: 1.5rem;
    }
    
    /* Sidebar text */
    .css-1d391kg p, .css-1d391kg label {
        color: #cbd5e0;
    }
    
    /* Chart Container */
    .js-plotly-plot {
        border-radius: 16px;
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
        background: white;
        padding: 1rem;
    }
    
    /* Scrollbar Styling */
    ::-webkit-scrollbar {
        width: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(0, 0, 0, 0.1);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #2c5282 0%, #2a4365 100%);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #2a4365 0%, #2c5282 100%);
    }
    
    /* Professional Card Effect */
    .premium-card {
        background: rgba(255, 255, 255, 0.98) !important;
        backdrop-filter: blur(10px);
        border-radius: 12px;
        padding: 2rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
        border: 1px solid rgba(226, 232, 240, 0.3);
        margin: 1rem 0;
        color: #1a202c !important;
    }
    
    /* Force dark text in all card content */
    .premium-card, .premium-card *, .premium-card *::before, .premium-card *::after {
        color: #1a202c !important;
    }
    
    .premium-card h1, .premium-card h2, .premium-card h3, .premium-card h4, .premium-card h5, .premium-card h6 {
        color: #1a202c !important;
    }
    
    .premium-card p, .premium-card div, .premium-card span, .premium-card li, .premium-card td, .premium-card th {
        color: #1a202c !important;
    }
    
    /* Streamlit markdown in cards */
    .premium-card .stMarkdown, .premium-card .stMarkdown * {
        color: #1a202c !important;
    }
    
    /* Streamlit dataframe in cards */
    .premium-card [data-testid="stDataFrame"] {
        color: #1a202c !important;
    }
    
    .premium-card [data-testid="stDataFrame"] * {
        color: #1a202c !important;
    }
    
    /* Glow Effect */
    .glow {
        box-shadow: 0 0 20px rgba(102, 126, 234, 0.5);
    }
    
    /* Force all text in response areas to be dark */
    .premium-card .stMarkdown p,
    .premium-card .stMarkdown div,
    .premium-card .stMarkdown span,
    .premium-card .stMarkdown li,
    .premium-card .stMarkdown td,
    .premium-card .stMarkdown th {
        color: #1a202c !important;
    }
    
    /* Force text in all Streamlit components inside cards */
    .premium-card [class*="st"] {
        color: #1a202c !important;
    }
    
    .premium-card [class*="st"] * {
        color: #1a202c !important;
    }
    
    /* Override any light text colors */
    .premium-card *:not(button):not(input):not(select):not(textarea) {
        color: #1a202c !important;
    }
    </style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "api_url" not in st.session_state:
        st.session_state.api_url = API_URL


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
            with st.spinner("Processing your query..."):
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

