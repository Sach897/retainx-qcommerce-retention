-- ============================================================================
-- RetainX · Phase 2 — SQL Retention Diagnostics
-- Dialect: DuckDB (portable to PostgreSQL with minor changes)
-- Source tables: data/clean_transactions.parquet, data/customer_orders.parquet
-- Run: duckdb -c ".read sql/retention_diagnostics.sql"
-- ============================================================================

-- ---------------------------------------------------------------------------
-- Q1. MONTHLY COHORT RETENTION MATRIX
-- The single most important retention artifact: for each acquisition cohort,
-- what % is still ordering k months later?
-- ---------------------------------------------------------------------------
WITH orders AS (
    SELECT * FROM 'data/customer_orders.parquet'
),
firsts AS (
    SELECT "Customer ID" AS cust,
           DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM orders GROUP BY 1
),
activity AS (
    SELECT o."Customer ID" AS cust,
           f.cohort_month,
           DATEDIFF('month', f.cohort_month, DATE_TRUNC('month', o.order_date)) AS month_index
    FROM orders o JOIN firsts f ON o."Customer ID" = f.cust
)
SELECT cohort_month,
       COUNT(DISTINCT CASE WHEN month_index = 0 THEN cust END)  AS m0,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN month_index = 1 THEN cust END)
             / COUNT(DISTINCT CASE WHEN month_index = 0 THEN cust END), 1) AS m1_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN month_index = 3 THEN cust END)
             / COUNT(DISTINCT CASE WHEN month_index = 0 THEN cust END), 1) AS m3_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN month_index = 6 THEN cust END)
             / COUNT(DISTINCT CASE WHEN month_index = 0 THEN cust END), 1) AS m6_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN month_index = 12 THEN cust END)
             / COUNT(DISTINCT CASE WHEN month_index = 0 THEN cust END), 1) AS m12_pct
FROM activity
GROUP BY 1 ORDER BY 1;

-- ---------------------------------------------------------------------------
-- Q2. RFM BASE TABLE (inputs to Phase 3 segmentation)
-- Recency = days since last order at snapshot; Frequency = orders; Monetary = revenue
-- ---------------------------------------------------------------------------
WITH orders AS (SELECT * FROM 'data/customer_orders.parquet'),
snapshot AS (SELECT MAX(order_date) AS snap FROM orders)
SELECT o."Customer ID"                                     AS cust,
       DATEDIFF('day', MAX(o.order_date), s.snap)          AS recency_days,
       COUNT(*)                                            AS frequency,
       ROUND(SUM(o.revenue), 2)                            AS monetary,
       ROUND(AVG(o.revenue), 2)                            AS aov,
       DATEDIFF('day', MIN(o.order_date), MAX(o.order_date)) AS tenure_days,
       ROUND(AVG(o.gap_days), 1)                           AS avg_gap_days
FROM orders o CROSS JOIN snapshot s
GROUP BY 1, s.snap;

-- ---------------------------------------------------------------------------
-- Q3. REPEAT-PURCHASE FUNNEL (AARRR "Revenue/Retention" stage)
-- What share of customers ever reach order #2, #3, #5, #10?
-- ---------------------------------------------------------------------------
WITH orders AS (SELECT * FROM 'data/customer_orders.parquet'),
ranked AS (
    SELECT "Customer ID" AS cust,
           ROW_NUMBER() OVER (PARTITION BY "Customer ID" ORDER BY order_date) AS order_n
    FROM orders
)
SELECT COUNT(DISTINCT cust)                                              AS acquired,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN order_n >= 2  THEN cust END) / COUNT(DISTINCT cust), 1) AS reach_order2_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN order_n >= 3  THEN cust END) / COUNT(DISTINCT cust), 1) AS reach_order3_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN order_n >= 5  THEN cust END) / COUNT(DISTINCT cust), 1) AS reach_order5_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN order_n >= 10 THEN cust END) / COUNT(DISTINCT cust), 1) AS reach_order10_pct
FROM ranked;

-- ---------------------------------------------------------------------------
-- Q4. CHURN LABELING (non-contractual definition, per Doc 03)
-- Churned = no order in the last 90 days of the observation window
-- (90d ≈ between median gap 25d and p90 gap 135d; validated vs BG/NBD in Phase 3)
-- ---------------------------------------------------------------------------
WITH orders AS (SELECT * FROM 'data/customer_orders.parquet'),
snapshot AS (SELECT MAX(order_date) AS snap FROM orders)
SELECT CASE WHEN DATEDIFF('day', MAX(o.order_date), s.snap) > 90
            THEN 'churned' ELSE 'active' END AS status,
       COUNT(DISTINCT o."Customer ID")       AS customers,
       ROUND(SUM(o.revenue), 0)              AS lifetime_revenue
FROM orders o CROSS JOIN snapshot s
GROUP BY o."Customer ID", s.snap
QUALIFY TRUE  -- (DuckDB) keep per-customer rows, aggregate below
;
-- Simpler aggregate version:
WITH orders AS (SELECT * FROM 'data/customer_orders.parquet'),
snapshot AS (SELECT MAX(order_date) AS snap FROM orders),
cust AS (
    SELECT o."Customer ID" AS cust,
           DATEDIFF('day', MAX(o.order_date), s.snap) AS recency,
           SUM(o.revenue) AS ltv
    FROM orders o CROSS JOIN snapshot s GROUP BY 1, s.snap
)
SELECT CASE WHEN recency > 90 THEN 'churned' ELSE 'active' END AS status,
       COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct,
       ROUND(SUM(ltv), 0) AS lifetime_revenue,
       ROUND(100.0 * SUM(ltv) / SUM(SUM(ltv)) OVER (), 1) AS revenue_pct
FROM cust GROUP BY 1;

-- ---------------------------------------------------------------------------
-- Q5. VALUE-AT-RISK: high-value customers going quiet
-- Top-decile lifetime value AND recency drifting past their own typical gap
-- → this is the priority intervention list the churn model will refine.
-- ---------------------------------------------------------------------------
WITH orders AS (SELECT * FROM 'data/customer_orders.parquet'),
snapshot AS (SELECT MAX(order_date) AS snap FROM orders),
cust AS (
    SELECT o."Customer ID" AS cust,
           SUM(o.revenue) AS ltv,
           COUNT(*) AS freq,
           AVG(o.gap_days) AS avg_gap,
           DATEDIFF('day', MAX(o.order_date), s.snap) AS recency
    FROM orders o CROSS JOIN snapshot s GROUP BY 1, s.snap
),
scored AS (
    SELECT *, NTILE(10) OVER (ORDER BY ltv DESC) AS value_decile FROM cust
)
SELECT COUNT(*)                         AS at_risk_high_value_customers,
       ROUND(SUM(ltv), 0)               AS revenue_at_risk,
       ROUND(AVG(recency), 0)           AS avg_days_silent
FROM scored
WHERE value_decile = 1 AND freq >= 3
  AND recency > 2 * avg_gap AND recency <= 180;
