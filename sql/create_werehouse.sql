CREATE SCHEMA IF NOT EXISTS warehouse;

CREATE TABLE IF NOT EXISTS warehouse.fact_opportunity (
    opportunity_key SERIAL PRIMARY KEY,
    opportunity_id TEXT UNIQUE NOT NULL,
    account_id TEXT,
    owner_id TEXT,
    campaign_id TEXT,
    opportunity_name TEXT,
    stage_name TEXT,
    probability INTEGER,
    forecast_category TEXT,
    opportunity_type TEXT,
    lead_source TEXT,
    amount NUMERIC(18,2),
    close_date DATE,
    created_date TIMESTAMP,
    is_closed BOOLEAN,
    is_won BOOLEAN,
    next_step TEXT
);
CREATE TABLE IF NOT EXISTS warehouse.dim_account (
    account_key SERIAL PRIMARY KEY,
    account_id TEXT UNIQUE NOT NULL,
    account_name TEXT,
    account_type TEXT,
    industry TEXT,
    annual_revenue NUMERIC(18,2),
    number_of_employees INTEGER,
    billing_country TEXT,
    billing_state TEXT,
    website TEXT,
    rating TEXT,
    owner_id TEXT,
    created_date TIMESTAMP,
    vertical TEXT,
    engagement_tier TEXT,
    expansion_likelihood NUMERIC(5,2),
    health_score NUMERIC(5,2)
);
CREATE TABLE IF NOT EXISTS warehouse.dim_campaign (
    campaign_key SERIAL PRIMARY KEY,
    campaign_id TEXT UNIQUE NOT NULL,
    campaign_name TEXT,
    campaign_type TEXT,
    campaign_status TEXT,
    start_date DATE,
    end_date DATE,
    budgeted_cost NUMERIC(18,2),
    actual_cost NUMERIC(18,2),
    expected_revenue NUMERIC(18,2)
);
CREATE TABLE IF NOT EXISTS warehouse.dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE UNIQUE NOT NULL,
    year INTEGER,
    quarter INTEGER,
    month INTEGER,
    month_name VARCHAR(20),
    day INTEGER,
    day_name VARCHAR(20)
);