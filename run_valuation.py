# run_valuation.py
from config import get_db_engine
from sqlalchemy import text
import pandas as pd

def run_intrinsic_valuation():
    """Run the Graham Number valuation query"""
    print("🧮 Running intrinsic value calculations...\n")
    
    engine = get_db_engine()
    if not engine:
        print("❌ Could not connect to database")
        return
    
    # The Graham Number query from your README
    query = text("""
        WITH latest_price AS (
            SELECT ticker, close_price,
                   ROW_NUMBER() OVER(PARTITION BY ticker ORDER BY trade_date DESC) as rn
            FROM daily_prices
        ),
        latest_fundamentals AS (
            SELECT ticker, eps, bvps, expected_growth_rate,
                   ROW_NUMBER() OVER(PARTITION BY ticker ORDER BY year DESC, quarter DESC) as rn
            FROM financial_metrics
        )
        SELECT 
            s.ticker,
            s.company_name,
            p.close_price AS market_price,
            
            -- Graham Number: SQRT(22.5 * EPS * BVPS)
            ROUND(
                SQRT(22.5 * NULLIF(f.eps, 0) * NULLIF(f.bvps, 0)), 
                2
            ) AS intrinsic_value_estimate,
            
            -- Margin of Safety (%)
            ROUND(
                ((SQRT(22.5 * NULLIF(f.eps, 0) * NULLIF(f.bvps, 0)) - p.close_price) / 
                NULLIF(p.close_price, 0)) * 100, 
                2
            ) AS margin_of_safety_pct,

            -- Valuation Status
            CASE 
                WHEN p.close_price < (SQRT(22.5 * NULLIF(f.eps, 0) * NULLIF(f.bvps, 0)) * 0.70) THEN 'Strong Undervalued (Discounts > 30%)'
                WHEN p.close_price <= SQRT(22.5 * NULLIF(f.eps, 0) * NULLIF(f.bvps, 0)) THEN 'Fair Value Range'
                ELSE 'Premium / Overvalued'
            END AS evaluation_status

        FROM idx_stocks s
        JOIN latest_price p ON s.ticker = p.ticker AND p.rn = 1
        JOIN latest_fundamentals f ON s.ticker = f.ticker AND f.rn = 1
        WHERE f.eps > 0 AND f.bvps > 0
        ORDER BY margin_of_safety_pct DESC;
    """)
    
    try:
        # Execute the query and get results as a DataFrame
        with engine.connect() as conn:
            result = conn.execute(query)
            df = pd.DataFrame(result.fetchall(), columns=result.keys())
        
        if df.empty:
            print("⚠️  No stocks with complete data found.")
            return
        
        # Display results
        print("=" * 80)
        print("📊 INTRINSIC VALUE ANALYSIS")
        print("=" * 80)
        
        for _, row in df.iterrows():
            print(f"\n🏢 {row['company_name']} ({row['ticker']})")
            print(f"   Current Market Price: Rp {row['market_price']:,.0f}")
            print(f"   Graham Number (Intrinsic Value): Rp {row['intrinsic_value_estimate']:,.0f}")
            print(f"   Margin of Safety: {row['margin_of_safety_pct']:.2f}%")
            print(f"   Status: {row['evaluation_status']}")
        
        print("\n" + "=" * 80)
        print(f"Analyzed {len(df)} stock(s)")
        
    except Exception as e:
        print(f"❌ ERROR running query: {e}")
    finally:
        engine.dispose()

if __name__ == "__main__":
    run_intrinsic_valuation()