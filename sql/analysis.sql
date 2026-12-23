-- KPI 1: Total Opportunity Amount
SELECT
    SUM(amount) AS total_opportunity_amount
FROM warehouse.fact_opportunity;

-- KPI 2: Total Opportunities
SELECT
    COUNT(*) AS total_opportunities
FROM warehouse.fact_opportunity;

-- KPI 3: Won vs Lost Opportunities
SELECT
COUNT(*) FILTER (WHERE is_won = TRUE) AS won_opportunities,
COUNT(*) FILTER (WHERE stage_name = 'Closed Lost') AS lost_opportunities
FROM warehouse.fact_opportunity;

-- KPI 4: Open Opportunities
SELECT
    COUNT(*) FILTER (WHERE is_closed = FALSE) AS open_opportunities
FROM warehouse.fact_opportunity;

-- KPI 5: Win Rate
SELECT
ROUND(
COUNT(*) FILTER (WHERE is_won = TRUE) * 100.0
/ NULLIF(COUNT(*) FILTER (WHERE is_closed = TRUE), 0),
2
) AS win_rate_percentage
FROM warehouse.fact_opportunity;

-- KPI 6: Average Opportunity Amount
SELECT
    ROUND(AVG(amount), 2) AS average_opportunity_amount
FROM warehouse.fact_opportunity;

-- KPI 7: Won Opportunity Amount
SELECT
    SUM(amount) AS won_opportunity_amount
FROM warehouse.fact_opportunity
WHERE is_won = TRUE;

-- KPI 8: Lost Opportunity Amount
SELECT
    SUM(amount) AS lost_opportunity_amount
FROM warehouse.fact_opportunity
WHERE stage_name = 'Closed Lost';

-- KPI 9: Opportunities by Stage
SELECT
    stage_name,
    COUNT(*) AS total_opportunities,
    SUM(amount) AS total_amount
FROM warehouse.fact_opportunity
GROUP BY stage_name
ORDER BY total_opportunities DESC;

-- KPI 10: Monthly Opportunity Analysis
SELECT
    DATE_TRUNC('month', close_date) AS opportunity_month,
    COUNT(*) AS total_opportunities,
    SUM(amount) AS total_amount
FROM warehouse.fact_opportunity
WHERE close_date IS NOT NULL
GROUP BY DATE_TRUNC('month', close_date)
ORDER BY opportunity_month;

-- KPI 11: Campaign Performance
SELECT
    c.campaign_name,
    COUNT(f.opportunity_id) AS total_opportunities,
    COALESCE(SUM(f.amount), 0) AS total_opportunity_amount
FROM warehouse.dim_campaign c
LEFT JOIN warehouse.fact_opportunity f
    ON c.campaign_id = f.campaign_id
GROUP BY c.campaign_name
ORDER BY total_opportunity_amount DESC;

-- KPI 12: Account Performance
SELECT
    a.account_name,
    COUNT(f.opportunity_id) AS total_opportunities,
    COALESCE(SUM(f.amount), 0) AS total_opportunity_amount
FROM warehouse.dim_account a
LEFT JOIN warehouse.fact_opportunity f
    ON a.account_id = f.account_id
GROUP BY a.account_name
ORDER BY total_opportunity_amount DESC;

-- KPI 13: Account Types
SELECT
    account_type,
    COUNT(*) AS total_accounts
FROM warehouse.dim_account
GROUP BY account_type
ORDER BY total_accounts DESC;

-- KPI 14: Win/Loss Analysis by Account Type
SELECT
a.account_type,
COUNT(*) FILTER (WHERE f.is_won = TRUE) AS won_opportunities,
COUNT(*) FILTER (WHERE f.stage_name = 'Closed Lost') AS lost_opportunities,
COUNT(*) AS total_opportunities
FROM warehouse.dim_account a
JOIN warehouse.fact_opportunity f
ON a.account_id = f.account_id
GROUP BY a.account_type
ORDER BY won_opportunities DESC;

-- KPI 15: Opportunity Performance by Year
SELECT
d.year,
COUNT(f.opportunity_id) AS total_opportunities,
SUM(f.amount) AS total_opportunity_amount,
COUNT(*) FILTER (WHERE f.is_won = TRUE) AS won_opportunities,
COUNT(*) FILTER (WHERE f.stage_name = 'Closed Lost') AS lost_opportunities
FROM warehouse.fact_opportunity f
JOIN warehouse.dim_date d
ON f.close_date = d.full_date
GROUP BY d.year
ORDER BY d.year;