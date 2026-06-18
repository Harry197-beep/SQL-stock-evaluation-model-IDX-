# ingest_data.py
import yfinance as yf
import pandas as pd
from sqlalchemy import text
from datetime import datetime
from config import get_db_engine
import sys

def get_company_info(ticker):
    """Fetch company basic information"""
    print(f"📊 Fetching company info for {ticker}...")
    stock = yf.Ticker(ticker)
    info = stock.info
    
    return {
        'ticker': ticker.replace('.JK', ''),  # Remove .JK suffix for our database
        'company_name': info.get('longName', ticker),
        'sector': info.get('sector', 'Unknown'),
        'sub_sector': info.get('industry', 'Unknown'),
        'listed_shares': info.get('sharesOutstanding', 0)
    }

def get_daily_prices(ticker, period='2y'):
    """Fetch historical daily prices"""
    print(f"📈 Fetching daily prices for {ticker} (last {period})...")
    stock = yf.Ticker(ticker)
    hist = stock.history(period=period)
    
    if hist.empty:
        print(f"⚠️  No price data found for {ticker}")
        return pd.DataFrame()
    
    # Clean and format the data - handle NaN values
    prices = []
    for date, row in hist.iterrows():
        # Skip rows where price data is missing (NaN)
        if pd.isna(row['Open']) or pd.isna(row['Close']):
            continue
            
        prices.append({
            'ticker': ticker.replace('.JK', ''),
            'trade_date': date.strftime('%Y-%m-%d'),
            'open_price': int(row['Open']),
            'high_price': int(row['High']),
            'low_price': int(row['Low']),
            'close_price': int(row['Close']),
            'volume': int(row['Volume']) if not pd.isna(row['Volume']) else 0
        })
    
    return pd.DataFrame(prices)

def get_financial_metrics(ticker):
    """Fetch financial metrics from financial statements"""
    print(f"💰 Fetching financial metrics for {ticker}...")
    stock = yf.Ticker(ticker)
    
    metrics = []
    
    # Get income statement for EPS
    try:
        income_stmt = stock.financials
        if income_stmt is not None and not income_stmt.empty:
            # Get the most recent 4 years
            for year in income_stmt.columns[:4]:
                eps = income_stmt.loc['Basic EPS', year] if 'Basic EPS' in income_stmt.index else None
                if eps and eps != 0:
                    metrics.append({
                        'ticker': ticker.replace('.JK', ''),
                        'year': year.year,
                        'quarter': 'FY',
                        'eps': float(eps),
                        'bvps': None,  # Will fill from balance sheet
                        'free_cash_flow': None,  # Will fill from cash flow
                        'expected_growth_rate': None,
                        'total_debt': None
                    })
    except Exception as e:
        print(f"⚠️  Could not fetch income statement: {e}")
    
    # Get balance sheet for BVPS and debt
    try:
        balance_sheet = stock.balance_sheet
        if balance_sheet is not None and not balance_sheet.empty:
            for year in balance_sheet.columns[:4]:
                total_equity = balance_sheet.loc['Stockholders Equity', year] if 'Stockholders Equity' in balance_sheet.index else None
                total_debt = balance_sheet.loc['Total Debt', year] if 'Total Debt' in balance_sheet.index else 0
                
                # Find matching year in metrics
                for metric in metrics:
                    if metric['year'] == year.year:
                        if total_equity:
                            # Get shares outstanding to calculate BVPS
                            shares = get_company_info(ticker)['listed_shares']
                            if shares > 0:
                                metric['bvps'] = float(total_equity / shares)
                        metric['total_debt'] = float(total_debt) if total_debt else 0
    except Exception as e:
        print(f"⚠️  Could not fetch balance sheet: {e}")
    
    # Get cash flow for Free Cash Flow
    try:
        cashflow = stock.cashflow
        if cashflow is not None and not cashflow.empty:
            for year in cashflow.columns[:4]:
                operating_cf = cashflow.loc['Operating Cash Flow', year] if 'Operating Cash Flow' in cashflow.index else 0
                capex = cashflow.loc['Capital Expenditure', year] if 'Capital Expenditure' in cashflow.index else 0
                
                # Find matching year in metrics
                for metric in metrics:
                    if metric['year'] == year.year:
                        if operating_cf and capex:
                            metric['free_cash_flow'] = float(operating_cf + capex)  # CapEx is negative
    except Exception as e:
        print(f"⚠️  Could not fetch cash flow: {e}")
    
    # Calculate expected growth rate (simple: average of last 3 years EPS growth)
    if len(metrics) >= 2:
        eps_values = [m['eps'] for m in metrics if m['eps'] is not None]
        if len(eps_values) >= 2:
            growth_rates = []
            for i in range(len(eps_values) - 1):
                if eps_values[i+1] != 0:
                    growth = (eps_values[i] - eps_values[i+1]) / abs(eps_values[i+1])
                    growth_rates.append(growth)
            if growth_rates:
                avg_growth = sum(growth_rates) / len(growth_rates)
                for metric in metrics:
                    metric['expected_growth_rate'] = round(avg_growth, 4)
    
    return pd.DataFrame(metrics)

def insert_company_info(engine, company_data):
    """Insert or update company information"""
    with engine.connect() as conn:
        sql = text("""
            INSERT INTO idx_stocks (ticker, company_name, sector, sub_sector, listed_shares)
            VALUES (:ticker, :company_name, :sector, :sub_sector, :listed_shares)
            ON CONFLICT (ticker) 
            DO UPDATE SET 
                company_name = EXCLUDED.company_name,
                sector = EXCLUDED.sector,
                sub_sector = EXCLUDED.sub_sector,
                listed_shares = EXCLUDED.listed_shares
        """)
        conn.execute(sql, company_data)
        conn.commit()
    print("✅ Company info saved to database")

def insert_daily_prices(engine, prices_df):
    """Insert daily price data"""
    if prices_df.empty:
        print("⚠️  No price data to insert")
        return
    
    with engine.connect() as conn:
        for _, row in prices_df.iterrows():
            sql = text("""
                INSERT INTO daily_prices (ticker, trade_date, open_price, high_price, low_price, close_price, volume)
                VALUES (:ticker, :trade_date, :open_price, :high_price, :low_price, :close_price, :volume)
                ON CONFLICT (ticker, trade_date) 
                DO UPDATE SET 
                    open_price = EXCLUDED.open_price,
                    high_price = EXCLUDED.high_price,
                    low_price = EXCLUDED.low_price,
                    close_price = EXCLUDED.close_price,
                    volume = EXCLUDED.volume
            """)
            conn.execute(sql, row.to_dict())
        conn.commit()
    print(f"✅ Inserted {len(prices_df)} daily price records")

def insert_financial_metrics(engine, metrics_df):
    """Insert financial metrics"""
    if metrics_df.empty:
        print("⚠️  No financial metrics to insert")
        return
    
    with engine.connect() as conn:
        for _, row in metrics_df.iterrows():
            sql = text("""
                INSERT INTO financial_metrics (ticker, year, quarter, eps, bvps, free_cash_flow, expected_growth_rate, total_debt)
                VALUES (:ticker, :year, :quarter, :eps, :bvps, :free_cash_flow, :expected_growth_rate, :total_debt)
                ON CONFLICT (ticker, year, quarter) 
                DO UPDATE SET 
                    eps = EXCLUDED.eps,
                    bvps = EXCLUDED.bvps,
                    free_cash_flow = EXCLUDED.free_cash_flow,
                    expected_growth_rate = EXCLUDED.expected_growth_rate,
                    total_debt = EXCLUDED.total_debt
            """)
            conn.execute(sql, row.to_dict())
        conn.commit()
    print(f"✅ Inserted {len(metrics_df)} financial metric records")

def ingest_stock(ticker):
    """Main function to ingest all data for a single stock"""
    print(f"\n{'='*60}")
    print(f"🚀 Starting data ingestion for {ticker}")
    print(f"{'='*60}\n")
    
    engine = get_db_engine()
    if not engine:
        print("❌ Could not connect to database. Aborting.")
        return
    
    try:
        # 1. Get and insert company info
        company_info = get_company_info(ticker)
        insert_company_info(engine, company_info)
        
        # 2. Get and insert daily prices
        prices_df = get_daily_prices(ticker)
        insert_daily_prices(engine, prices_df)
        
        # 3. Get and insert financial metrics
        metrics_df = get_financial_metrics(ticker)
        insert_financial_metrics(engine, metrics_df)
        
        print(f"\n🎉 SUCCESS! All data for {ticker} has been ingested.")
        print(f"   - Company info: ✅")
        print(f"   - Daily prices: {len(prices_df)} records ✅")
        print(f"   - Financial metrics: {len(metrics_df)} records ✅")
        
    except Exception as e:
        print(f"\n❌ ERROR during ingestion: {e}")
    finally:
        engine.dispose()

if __name__ == "__main__":
    # Check if ticker was provided as command line argument
    if len(sys.argv) > 1:
        ticker = sys.argv[1]
    else:
        # Default ticker for testing
        ticker = input("Enter IDX ticker (e.g., BBCA.JK, BBRI.JK): ").strip()
    
    # Ensure ticker has .JK suffix
    if not ticker.endswith('.JK'):
        ticker += '.JK'
    
    ingest_stock(ticker)