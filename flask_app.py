# flask_app.py
from flask import Flask, render_template, request, jsonify
from sqlalchemy import text
from config import get_db_engine
from ingest_data import (
    get_company_info, get_daily_prices, get_financial_metrics,
    insert_company_info, insert_daily_prices, insert_financial_metrics
)
import json

app = Flask(__name__)
engine = get_db_engine()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analyze/<ticker>', methods=['GET'])
def analyze_stock(ticker):
    ticker = ticker.upper()
    db_ticker = ticker.replace('.JK', '')
    full_ticker = f"{db_ticker}.JK"
    
    try:
        # Check if exists
        with engine.connect() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM idx_stocks WHERE ticker = :t"), 
                {"t": db_ticker}
            ).fetchone()
        
        if not exists:
            company_info = get_company_info(full_ticker)
            insert_company_info(engine, company_info)
            prices_df = get_daily_prices(full_ticker)
            insert_daily_prices(engine, prices_df)
            metrics_df = get_financial_metrics(full_ticker)
            insert_financial_metrics(engine, metrics_df)
        
        # Get valuation
        query = text("""
            WITH latest_price AS (
                SELECT ticker, close_price, trade_date,
                       ROW_NUMBER() OVER(PARTITION BY ticker ORDER BY trade_date DESC) as rn
                FROM daily_prices
            ),
            latest_fundamentals AS (
                SELECT ticker, eps, bvps,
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
            return jsonify({
                'success': True,
                'data': {
                    'ticker': db_ticker,
                    'companyName': result.company_name,
                    'sector': result.sector,
                    'marketPrice': result.market_price,
                    'grahamNumber': result.intrinsic_value,
                    'marginOfSafety': result.margin_of_safety,
                    'status': result.status.lower().replace(' ', '_'),
                    'statusText': result.status
                }
            })
        else:
            return jsonify({'success': False, 'error': 'No data found'}), 404
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)