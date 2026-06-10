-- Stock Analyst Agent: Database Schema
-- Run this against your local PostgreSQL instance before starting ingestion

CREATE TABLE daily_market_prices (
    id SERIAL PRIMARY KEY,
    ticker VARCHAR(10) NOT NULL,
    ts TIMESTAMP NOT NULL,
    price DOUBLE PRECISION NOT NULL,
    ema9 DOUBLE PRECISION,
    ema21 DOUBLE PRECISION,
    ema50 DOUBLE PRECISION,
    CONSTRAINT unique_ticker_timestamp UNIQUE (ticker, ts)
);

-- Composite index for high-speed chronological filtering and multi-ticker joins
CREATE INDEX idx_ticker_timestamp ON daily_market_prices (ticker, ts DESC);
