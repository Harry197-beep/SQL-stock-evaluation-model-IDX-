# app.py
import streamlit as st
import pandas as pd
from sqlalchemy import text
from config import get_db_engine
from ingest_data import (
    get_company_info, get_daily_prices, get_financial_metrics,
    insert_company_info, insert_daily_prices, insert_financial_metrics
)
import json

st.set_page_config(page_title="IDX Intrinsic Value Analyzer", layout="wide", page_icon="🇮🇩")

# Custom CSS for professional look
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #0a0e1a 0%, #131825 100%);
        padding: 2rem;
    }
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        color: #e4e7eb;
        border-radius: 12px;
        padding: 1rem;
    }
    .stButton > button {
        background: linear-gradient(135deg, #00d9ff 0%, #0099cc 100%);
        border: none;
        border-radius: 12px;
        padding: 1rem 2rem;
        color: white;
        font-weight: 600;
    }
    .metric-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_engine_cached():
    return get_db_engine()

engine = get_engine_cached()

st.title("🇮 IDX Intrinsic Value Analyzer")
st.markdown("Enter any IDX stock ticker to fetch real-time data and calculate its Graham Number intrinsic value.")

col1, col2 = st.columns([2, 1])
with col1:
    raw_ticker = st.text_input("Enter Ticker (e.g., BBCA, BBRI, TLKM):", "BBCA").strip().upper()
with col2:
    analyze_btn = st.button("🔍 Analyze Stock", type="primary", use_container_width=True)

if analyze_btn and engine:
    ticker = raw_ticker if raw_ticker.endswith('.JK') else f"{raw_ticker}.JK"
    db_ticker = raw_ticker.replace('.JK', '')
    
    with st.spinner(f"📡 Fetching data for {db_ticker}..."):
        # Check if exists
        with engine.connect() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM idx_stocks WHERE ticker = :t"), 
                {"t": db_ticker}
            ).fetchone()
        
        if not exists:
            try:
                company_info = get_company_info(ticker)
                insert_company_info(engine, company_info)
                prices_df = get_daily_prices(ticker)
                insert_daily_prices(engine, prices_df)
                metrics_df = get_financial_metrics(ticker)
                insert_financial_metrics(engine, metrics_df)
                st.success(f"✅ Data ingested for {db_ticker}!")
            except Exception as e:
                st.error(f"❌ Error: {e}")
                st.stop()
    
    # Run valuation query
    query = text("""
        WITH latest_price AS (
            SELECT ticker, close_price, trade_date,
                   ROW_NUMBER() OVER(PARTITION BY ticker ORDER BY trade_date DESC) as rn
            FROM daily_prices
        ),
        latest_fundamentals AS (
            SELECT ticker, eps, bvps, expected_growth_rate,
                   ROW_NUMBER() OVER(PARTITION BY ticker ORDER BY year DESC, quarter DESC) as rn
            FROM financial_metrics
        )
        SELECT 
            s.company_name,
            s.sector,
            p.close_price AS market_price,
            ROUND(SQRT(22.5 * NULLIF(f.eps, 0) * NULLIF(f.bvps, 0)), 2) AS intrinsic_value,
            ROUND(((SQRT(22.5 * NULLIF(f.eps, 0) * NULLIF(f.bvps, 0)) - p.close_price) / NULLIF(p.close_price, 0)) * 100, 2) AS margin_of_safety,
            CASE 
                WHEN p.close_price < (SQRT(22.5 * NULLIF(f.eps, 0) * NULLIF(f.bvps, 0)) * 0.70) THEN 'Strong Undervalued'
                WHEN p.close_price <= SQRT(22.5 * NULLIF(f.eps, 0) * NULLIF(f.bvps, 0)) THEN 'Fair Value'
                ELSE 'Premium / Overvalued'
            END AS status
        FROM idx_stocks s
        JOIN latest_price p ON s.ticker = p.ticker AND p.rn = 1
        JOIN latest_fundamentals f ON s.ticker = f.ticker AND f.rn = 1
        WHERE s.ticker = :ticker AND f.eps > 0 AND f.bvps > 0;
    """)
    
    with engine.connect() as conn:
        result = conn.execute(query, {"ticker": db_ticker}).fetchone()
    
    if result:
        # Display Results
        st.subheader(f"📊 {result.company_name} ({db_ticker})")
        st.text(f"{result.sector}")
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Market Price", f"Rp {result.market_price:,.0f}")
        col2.metric("Graham Number", f"Rp {result.intrinsic_value:,.0f}")
        col3.metric("Margin of Safety", f"{result.margin_of_safety:.2f}%")
        col4.metric("Status", result.status)
        
        # Price Chart
        st.subheader("📈 Price History")
        chart_query = text("""
            SELECT trade_date, close_price 
            FROM daily_prices 
            WHERE ticker = :ticker 
            ORDER BY trade_date DESC 
            LIMIT 180
        """)
        with engine.connect() as conn:
            chart_df = pd.read_sql(chart_query, conn, params={"ticker": db_ticker})
        chart_df['trade_date'] = pd.to_datetime(chart_df['trade_date'])
        st.line_chart(chart_df.set_index('trade_date')['close_price'])

# AI Section
st.markdown("---")
st.subheader("🤖 AI Stock Analyst")
ai_question = st.text_input("Ask me anything about stocks...", placeholder="e.g., 'Which stocks are undervalued?'")
if ai_question:
    with st.spinner("🤔 AI is analyzing..."):
        try:
            from ai_assistant import ask_ai
            answer = ask_ai(ai_question)
            st.write(answer)
        except Exception as e:
            st.error(f"Error: {e}")