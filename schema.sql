-- 1. Company Information
CREATE TABLE idx_stocks (
    ticker VARCHAR(4) PRIMARY KEY,
    company_name VARCHAR(100) NOT NULL,
    sector VARCHAR(50),
    sub_sector VARCHAR(50),
    listed_shares BIGINT NOT NULL
);

-- 2. Technical & Price Aggregations
CREATE TABLE daily_prices (
    ticker VARCHAR(4) REFERENCES idx_stocks(ticker),
    trade_date DATE NOT NULL,
    open_price INT NOT NULL,
    high_price INT NOT NULL,
    low_price INT NOT NULL,
    close_price INT NOT NULL,
    volume BIGINT NOT NULL,
    PRIMARY KEY (ticker, trade_date)
);

-- 3. Standardized Financial Metrics
CREATE TABLE financial_metrics (
    ticker VARCHAR(4) REFERENCES idx_stocks(ticker),
    year INT NOT NULL,
    quarter VARCHAR(2) NOT NULL,
    eps DECIMAL(10, 2) NOT NULL,
    bvps DECIMAL(10, 2) NOT NULL,
    free_cash_flow DECIMAL(18, 2),
    expected_growth_rate DECIMAL(4, 2),
    total_debt DECIMAL(18, 2),
    PRIMARY KEY (ticker, year, quarter)
);