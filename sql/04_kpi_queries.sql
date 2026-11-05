-- =============================================================================
-- FILE: sql/04_kpi_queries.sql
-- PROJECT: Cashew Trade Intelligence -- Konkan Kernel Traders
-- PURPOSE: Reference SQL for all 19 KPIs defined in docs/KPI_DEFINITIONS.md
--          Each query is standalone and can be run independently.
--          Adjust date filters to restrict to a specific period.
--
-- DISCLAIMER: All data is SYNTHETIC and generated for portfolio demonstration.
--
-- KPIs covered:
--   KPI-01  Net Sales Revenue (ex-GST)
--   KPI-02  Total Volume Sold (Tonnage)
--   KPI-03  Average Selling Price per kg (ASP)
--   KPI-04  Average Order Value (AOV)
--   KPI-05  Year-over-Year Revenue Growth %
--   KPI-06  Cost of Goods Sold (COGS)
--   KPI-07  Gross Profit Amount
--   KPI-08  Gross Margin Percentage
--   KPI-09  Gross Profit per kg (Unit Contribution)
--   KPI-10  Total Landed Procurement Spend
--   KPI-11  Freight & Handling Logistics Burden %
--   KPI-12  Purchase Price Variance (PPV) vs Scenario Standard
--   KPI-13  Annualized Inventory Turnover
--   KPI-14  Days Sales of Inventory (DSI)
--   KPI-15  Stockout Rate & Order Fill Rate
--   KPI-16  Stock Ageing Index (> 60 Days)
--   KPI-17  As-Of Days Sales Outstanding (DSO)
--   KPI-18  Accounts Receivable Overdue Ratio %
--   KPI-19  Collection Efficiency Index (CEI)
-- =============================================================================

-- ---------------------------------------------------------------------------
-- SECTION 1: SALES & REVENUE KPIs (KPI-01 through KPI-05)
-- ---------------------------------------------------------------------------

-- KPI-01: Net Sales Revenue (ex-GST) — 3-year total
-- Formula: SUM(net_taxable_amount)
SELECT
    'KPI-01' AS kpi_id,
    'Net Sales Revenue (ex-GST)' AS kpi_name,
    '3-Year Total' AS period,
    ROUND(SUM(net_taxable_amount), 2) AS value_inr,
    'INR' AS unit
FROM fact_sales_item;

-- KPI-01b: Annual breakdown
SELECT
    'KPI-01' AS kpi_id,
    year,
    COUNT(DISTINCT invoice_id)                     AS invoices,
    ROUND(SUM(net_taxable_amount), 2)              AS net_revenue_inr,
    ROUND(SUM(gross_amount), 2)                    AS gross_sales_inr,
    ROUND(SUM(discount_amount), 2)                 AS total_discounts_inr,
    ROUND(SUM(gst_amount), 2)                      AS gst_collected_inr
FROM fact_sales_item
GROUP BY year
ORDER BY year;


-- KPI-02: Total Volume Sold (Tonnage) — annual
-- Formula: SUM(quantity_kg) / 1000
SELECT
    'KPI-02' AS kpi_id,
    year,
    ROUND(SUM(quantity_kg), 2)       AS total_kg,
    ROUND(SUM(quantity_kg) / 1000.0, 3) AS total_mt
FROM fact_sales_item
GROUP BY year
ORDER BY year;


-- KPI-03: Average Selling Price per kg (ASP)
-- Formula: Net Revenue / Total Volume (kg)
SELECT
    'KPI-03' AS kpi_id,
    year,
    grade_band,
    ROUND(SUM(net_taxable_amount) / NULLIF(SUM(quantity_kg), 0), 2) AS asp_per_kg
FROM fact_sales_item
GROUP BY year, grade_band
ORDER BY year, asp_per_kg DESC;


-- KPI-04: Average Order Value (AOV)
-- Formula: Net Revenue / DISTINCT invoice count
SELECT
    'KPI-04' AS kpi_id,
    year,
    customer_tier,
    COUNT(DISTINCT invoice_id)                                              AS invoice_count,
    ROUND(SUM(net_taxable_amount) / NULLIF(COUNT(DISTINCT invoice_id), 0), 2) AS aov_inr
FROM fact_sales_item
GROUP BY year, customer_tier
ORDER BY year, aov_inr DESC;


-- KPI-05: Year-over-Year Revenue Growth %
-- Formula: (Revenue_T - Revenue_T-1) / Revenue_T-1
WITH annual_rev AS (
    SELECT
        year,
        SUM(net_taxable_amount) AS revenue
    FROM fact_sales_item
    GROUP BY year
)
SELECT
    'KPI-05'                                                             AS kpi_id,
    year,
    ROUND(revenue, 2)                                                    AS net_revenue_inr,
    ROUND(LAG(revenue) OVER (ORDER BY year), 2)                          AS prior_year_revenue_inr,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY year)) * 1.0 /
         NULLIF(LAG(revenue) OVER (ORDER BY year), 0) * 100,
        2
    )                                                                     AS yoy_growth_pct
FROM annual_rev
ORDER BY year;


-- ---------------------------------------------------------------------------
-- SECTION 2: PROFITABILITY & MARGIN KPIs (KPI-06 through KPI-09)
-- ---------------------------------------------------------------------------

-- KPI-06: Cost of Goods Sold (COGS)
-- Formula: SUM(total_cogs_amount)
SELECT
    'KPI-06' AS kpi_id,
    year,
    ROUND(SUM(total_cogs_amount), 2)                                     AS sales_cogs_inr,
    ROUND(SUM(total_cogs_amount) / NULLIF(SUM(net_taxable_amount), 0) * 100, 2) AS cogs_pct_of_revenue
FROM fact_sales_item
GROUP BY year
ORDER BY year;


-- KPI-07: Gross Profit Amount
-- Formula: Net Revenue - COGS
SELECT
    'KPI-07' AS kpi_id,
    year,
    ROUND(SUM(net_taxable_amount), 2)                AS net_revenue_inr,
    ROUND(SUM(total_cogs_amount), 2)                 AS cogs_inr,
    ROUND(SUM(net_taxable_amount - total_cogs_amount), 2) AS gross_profit_inr
FROM fact_sales_item
GROUP BY year
ORDER BY year;


-- KPI-08: Gross Margin % — blended and by grade band
-- Formula: Gross Profit / Net Revenue
SELECT
    'KPI-08' AS kpi_id,
    year,
    grade_band,
    ROUND(SUM(net_taxable_amount), 2)                                            AS net_revenue_inr,
    ROUND(SUM(net_taxable_amount - total_cogs_amount), 2)                        AS gross_profit_inr,
    ROUND(SUM(net_taxable_amount - total_cogs_amount) /
          NULLIF(SUM(net_taxable_amount), 0) * 100, 2)                           AS gross_margin_pct
FROM fact_sales_item
GROUP BY year, grade_band
ORDER BY year, gross_margin_pct DESC;


-- KPI-08b: Blended annual margin
SELECT
    'KPI-08b' AS kpi_id,
    year,
    ROUND(SUM(net_taxable_amount - total_cogs_amount) /
          NULLIF(SUM(net_taxable_amount), 0) * 100, 2) AS blended_gross_margin_pct
FROM fact_sales_item
GROUP BY year
ORDER BY year;


-- KPI-09: Gross Profit per kg (Unit Contribution)
-- Formula: Gross Profit / Total Volume (kg)
SELECT
    'KPI-09' AS kpi_id,
    year,
    sku_code,
    product_name,
    grade_band,
    ROUND(SUM(quantity_kg), 2)                                                        AS total_kg,
    ROUND(SUM(net_taxable_amount - total_cogs_amount) / NULLIF(SUM(quantity_kg), 0), 2) AS gp_per_kg
FROM fact_sales_item
GROUP BY year, sku_code, product_name, grade_band
ORDER BY year, gp_per_kg DESC;


-- ---------------------------------------------------------------------------
-- SECTION 3: PROCUREMENT & LANDED COST KPIs (KPI-10 through KPI-12)
-- ---------------------------------------------------------------------------

-- KPI-10: Total Landed Procurement Spend (excludes OPENING_BALANCE)
-- Formula: SUM(landed_cost_amount) from purchase receipt items
SELECT
    'KPI-10' AS kpi_id,
    year,
    ROUND(SUM(quantity_kg), 2)                AS total_purchased_kg,
    ROUND(SUM(base_amount), 2)                AS base_purchase_cost_inr,
    ROUND(SUM(allocated_freight), 2)          AS total_freight_inr,
    ROUND(SUM(allocated_handling), 2)         AS total_handling_inr,
    ROUND(SUM(landed_cost_amount), 2)         AS total_landed_spend_inr
FROM fact_purchase_item
GROUP BY year
ORDER BY year;


-- KPI-11: Logistics Burden % (Freight + Handling as % of Base)
-- Formula: SUM(freight + handling) / SUM(base_amount)
SELECT
    'KPI-11' AS kpi_id,
    year,
    ROUND(SUM(allocated_freight + allocated_handling), 2)  AS total_logistics_cost_inr,
    ROUND(SUM(base_amount), 2)                             AS total_base_cost_inr,
    ROUND(SUM(allocated_freight + allocated_handling) /
          NULLIF(SUM(base_amount), 0) * 100, 4)            AS logistics_burden_pct
FROM fact_purchase_item
GROUP BY year
ORDER BY year;


-- KPI-12: Purchase Price Variance (PPV) vs Scenario Standard Cost
-- Formula: SUM((actual_price - standard_cost) * qty) / SUM(standard_cost * qty)
SELECT
    'KPI-12' AS kpi_id,
    year,
    grade_band,
    ROUND(SUM(base_amount), 2)                                        AS actual_base_spend_inr,
    ROUND(SUM(standard_cost_inr * quantity_kg), 2)                    AS standard_spend_inr,
    ROUND(SUM((base_unit_price - standard_cost_inr) * quantity_kg), 2) AS ppv_amount_inr,
    ROUND(SUM((base_unit_price - standard_cost_inr) * quantity_kg) /
          NULLIF(SUM(standard_cost_inr * quantity_kg), 0) * 100, 4)   AS ppv_pct
FROM fact_purchase_item
GROUP BY year, grade_band
ORDER BY year, ppv_pct DESC;


-- KPI-12b: By supplier — top variance contributors
SELECT
    'KPI-12b' AS kpi_id,
    year,
    supplier_name,
    quality_band,
    ROUND(SUM(quantity_kg), 2)                                        AS qty_purchased_kg,
    ROUND(SUM((base_unit_price - standard_cost_inr) * quantity_kg) /
          NULLIF(SUM(standard_cost_inr * quantity_kg), 0) * 100, 4)   AS ppv_pct
FROM fact_purchase_item
GROUP BY year, supplier_name, quality_band
ORDER BY year, ABS(ppv_pct) DESC;


-- ---------------------------------------------------------------------------
-- SECTION 4: INVENTORY MANAGEMENT KPIs (KPI-13 through KPI-16)
-- ---------------------------------------------------------------------------

-- KPI-13: Annualized Inventory Turnover (calendar year windows)
-- Formula: (COGS / D) * 365 / Avg Daily Inventory Value
WITH daily_inv AS (
    SELECT
        snapshot_date,
        dd.year,
        SUM(closing_stock_kg * unit_cost_mac) AS daily_inv_value
    FROM fact_inventory_daily fid
    JOIN dim_date dd ON fid.snapshot_date = dd.calendar_date
    GROUP BY snapshot_date, dd.year
),
window_inv AS (
    SELECT
        year,
        COUNT(DISTINCT snapshot_date)   AS d_days,
        AVG(daily_inv_value)            AS avg_daily_inv_value
    FROM daily_inv
    GROUP BY year
),
window_cogs AS (
    SELECT
        year,
        SUM(total_cogs_amount) AS total_cogs
    FROM fact_sales_item
    GROUP BY year
)
SELECT
    'KPI-13' AS kpi_id,
    wi.year,
    ROUND(wi.avg_daily_inv_value, 2)                                     AS avg_daily_inv_value_inr,
    ROUND(wc.total_cogs, 2)                                              AS period_cogs_inr,
    wi.d_days,
    ROUND(((wc.total_cogs / wi.d_days) * 365.0) /
           NULLIF(wi.avg_daily_inv_value, 0), 2)                         AS annualized_turnover_times,
    ROUND(wi.avg_daily_inv_value / NULLIF(wc.total_cogs / wi.d_days, 0), 1) AS dsi_days
FROM window_inv wi
JOIN window_cogs wc ON wi.year = wc.year
ORDER BY wi.year;


-- KPI-14: Days Sales of Inventory (DSI) — same CTEs as KPI-13, extracted separately
-- (Combines the DSI column from KPI-13 with grade-level breakdown)
WITH daily_inv_sku AS (
    SELECT
        fid.sku_id,
        dd.year,
        COUNT(DISTINCT fid.snapshot_date)              AS d_days,
        AVG(fid.closing_stock_kg * fid.unit_cost_mac)  AS avg_daily_inv_value
    FROM fact_inventory_daily fid
    JOIN dim_date dd ON fid.snapshot_date = dd.calendar_date
    GROUP BY fid.sku_id, dd.year
),
cogs_sku AS (
    SELECT sku_id, year, SUM(total_cogs_amount) AS total_cogs
    FROM fact_sales_item
    GROUP BY sku_id, year
)
SELECT
    'KPI-14' AS kpi_id,
    dis.year,
    dis.sku_id,
    p.sku_code,
    p.grade_band,
    ROUND(dis.avg_daily_inv_value, 2)                                             AS avg_daily_inv_inr,
    ROUND(cs.total_cogs, 2)                                                       AS period_cogs_inr,
    ROUND(dis.avg_daily_inv_value / NULLIF(cs.total_cogs / dis.d_days, 0), 1)    AS dsi_days
FROM daily_inv_sku dis
JOIN cogs_sku cs   ON dis.sku_id = cs.sku_id AND dis.year = cs.year
JOIN dim_product p ON dis.sku_id = p.sku_id
ORDER BY dis.year, dsi_days DESC;


-- KPI-15a: Stockout Rate (% of SKU-days with zero closing stock)
SELECT
    'KPI-15a' AS kpi_id,
    dd.year,
    COUNT(*) AS total_sku_days,
    SUM(CASE WHEN fid.closing_stock_kg = 0 THEN 1 ELSE 0 END)   AS stockout_sku_days,
    ROUND(SUM(CASE WHEN fid.closing_stock_kg = 0 THEN 1.0 ELSE 0.0 END) /
          COUNT(*) * 100, 4)                                       AS stockout_rate_pct
FROM fact_inventory_daily fid
JOIN dim_date dd ON fid.snapshot_date = dd.calendar_date
GROUP BY dd.year
ORDER BY dd.year;


-- KPI-15b: Order Fill Rate = Fulfilled / (Fulfilled + Unmet)
SELECT
    'KPI-15b' AS kpi_id,
    combined.year,
    ROUND(SUM(combined.fulfilled_kg), 2)                                 AS fulfilled_kg,
    ROUND(SUM(combined.unmet_kg), 2)                                     AS unmet_kg,
    ROUND(SUM(combined.fulfilled_kg) + SUM(combined.unmet_kg), 2)        AS total_requested_kg,
    ROUND(SUM(combined.fulfilled_kg) /
          NULLIF(SUM(combined.fulfilled_kg) + SUM(combined.unmet_kg), 0) * 100, 2) AS fill_rate_pct
FROM (
    SELECT year, SUM(quantity_kg) AS fulfilled_kg, 0.0 AS unmet_kg
    FROM fact_sales_item
    GROUP BY year
    UNION ALL
    SELECT year, SUM(fulfilled_qty_kg) AS fulfilled_kg, SUM(unmet_qty_kg) AS unmet_kg
    FROM fact_unmet_demand
    GROUP BY year
) combined
GROUP BY combined.year
ORDER BY combined.year;


-- KPI-15c: Stockout seasonality — which trading seasons see most stockouts?
SELECT
    'KPI-15c' AS kpi_id,
    dd.trading_season,
    dd.is_festive_peak,
    COUNT(*) AS sku_days,
    SUM(CASE WHEN fid.stockout_flag THEN 1 ELSE 0 END) AS stockout_days,
    ROUND(SUM(CASE WHEN fid.stockout_flag THEN 1.0 ELSE 0.0 END) /
          COUNT(*) * 100, 2)                              AS stockout_pct
FROM fact_inventory_daily fid
JOIN dim_date dd ON fid.snapshot_date = dd.calendar_date
GROUP BY dd.trading_season, dd.is_festive_peak
ORDER BY stockout_pct DESC;


-- KPI-16: Stock Ageing Index — % of inventory (kg) aged > 60 days (latest month-end)
WITH latest_month AS (
    SELECT MAX(month_end_date) AS latest_date FROM fact_stock_age_monthly
)
SELECT
    'KPI-16' AS kpi_id,
    fsam.sku_id,
    fsam.sku_code,
    fsam.grade_band,
    fsam.month_end_date AS snapshot_date,
    ROUND(SUM(fsam.remaining_qty_kg), 2)                                              AS total_on_hand_kg,
    ROUND(SUM(CASE WHEN fsam.is_aged_over_60d = 1 THEN fsam.remaining_qty_kg ELSE 0 END), 2) AS aged_over_60d_kg,
    ROUND(SUM(CASE WHEN fsam.is_aged_over_60d = 1 THEN fsam.remaining_qty_kg ELSE 0 END) /
          NULLIF(SUM(fsam.remaining_qty_kg), 0) * 100, 2)                              AS aged_pct
FROM fact_stock_age_monthly fsam
JOIN latest_month lm ON fsam.month_end_date = lm.latest_date
GROUP BY fsam.sku_id, fsam.sku_code, fsam.grade_band, fsam.month_end_date
ORDER BY aged_pct DESC;


-- ---------------------------------------------------------------------------
-- SECTION 5: WORKING CAPITAL & AR KPIs (KPI-17 through KPI-19)
-- ---------------------------------------------------------------------------

-- KPI-17: Days Sales Outstanding (DSO) — as of 2024-12-31 and 2025-12-31
-- Formula: Open AR(T) / (GST-Inclusive Credit Sales in Period / 365)
WITH ar_as_of AS (
    -- Using fact_ar_aging_monthly for 2024-12-31
    SELECT
        '2024-12-31' AS as_of_date,
        SUM(open_balance) AS open_ar
    FROM fact_ar_aging_monthly
    WHERE month_end_date = '2024-12-31'
    UNION ALL
    SELECT
        '2025-12-31' AS as_of_date,
        SUM(open_balance) AS open_ar
    FROM fact_ar_aging_monthly
    WHERE month_end_date = '2025-12-31'
),
annual_sales AS (
    SELECT
        '2024-12-31' AS as_of_date,
        SUM(total_invoice_amount) AS gross_invoiced
    FROM sales_invoices
    WHERE invoice_date BETWEEN '2024-01-01' AND '2024-12-31'
    UNION ALL
    SELECT
        '2025-12-31' AS as_of_date,
        SUM(total_invoice_amount) AS gross_invoiced
    FROM sales_invoices
    WHERE invoice_date BETWEEN '2025-01-01' AND '2025-12-31'
)
SELECT
    'KPI-17' AS kpi_id,
    a.as_of_date,
    ROUND(a.open_ar, 2)                                                           AS open_ar_inr,
    ROUND(s.gross_invoiced, 2)                                                    AS annual_invoiced_inr,
    ROUND(a.open_ar / NULLIF(s.gross_invoiced / 365.0, 0), 1)                    AS dso_days
FROM ar_as_of a
JOIN annual_sales s ON a.as_of_date = s.as_of_date
ORDER BY a.as_of_date;


-- KPI-17b: DSO trend — month-by-month (trailing 12-month denominator for each month-end)
WITH monthly_open_ar AS (
    SELECT
        month_end_date,
        year,
        month_number,
        month_year,
        SUM(open_balance) AS open_ar
    FROM fact_ar_aging_monthly
    GROUP BY month_end_date, year, month_number, month_year
),
monthly_invoiced AS (
    SELECT
        me.month_end_date,
        SUM(si.total_invoice_amount) AS trailing_12m_invoiced
    FROM (
        SELECT MAX(calendar_date) AS month_end_date, year, month_number
        FROM dim_date GROUP BY year, month_number
    ) me
    JOIN sales_invoices si
         ON si.invoice_date BETWEEN DATE(me.month_end_date, '-364 days') AND me.month_end_date
    GROUP BY me.month_end_date
)
SELECT
    'KPI-17b'          AS kpi_id,
    moa.month_year,
    ROUND(moa.open_ar, 2)                                                   AS open_ar_inr,
    ROUND(mi.trailing_12m_invoiced, 2)                                       AS trailing_12m_invoiced_inr,
    ROUND(moa.open_ar / NULLIF(mi.trailing_12m_invoiced / 365.0, 0), 1)     AS dso_days
FROM monthly_open_ar moa
JOIN monthly_invoiced mi ON moa.month_end_date = mi.month_end_date
ORDER BY moa.month_end_date;


-- KPI-18: AR Overdue Ratio % — latest month-end
WITH latest AS (SELECT MAX(month_end_date) AS me FROM fact_ar_aging_monthly)
SELECT
    'KPI-18' AS kpi_id,
    f.month_end_date,
    ROUND(SUM(f.open_balance), 2)                                            AS total_open_ar_inr,
    ROUND(SUM(CASE WHEN f.is_overdue = 1 THEN f.open_balance ELSE 0 END), 2) AS overdue_ar_inr,
    ROUND(SUM(CASE WHEN f.is_overdue = 1 THEN f.open_balance ELSE 0 END) /
          NULLIF(SUM(f.open_balance), 0) * 100, 2)                            AS overdue_ratio_pct,
    COUNT(DISTINCT CASE WHEN f.is_overdue = 1 THEN f.invoice_id END)         AS overdue_invoice_count
FROM fact_ar_aging_monthly f
JOIN latest l ON f.month_end_date = l.me
GROUP BY f.month_end_date;


-- KPI-18b: Overdue aging bucket distribution at latest month-end
WITH latest AS (SELECT MAX(month_end_date) AS me FROM fact_ar_aging_monthly)
SELECT
    'KPI-18b'           AS kpi_id,
    f.month_end_date,
    f.aging_bucket,
    COUNT(DISTINCT f.invoice_id)              AS invoice_count,
    ROUND(SUM(f.open_balance), 2)             AS bucket_open_ar_inr
FROM fact_ar_aging_monthly f
JOIN latest l ON f.month_end_date = l.me
WHERE f.is_overdue = 1
GROUP BY f.month_end_date, f.aging_bucket
ORDER BY f.aging_bucket;


-- KPI-19: Collection Efficiency Index (CEI) — annual
-- Formula: Collections / (Opening AR + Credit Sales - Ending AR Not Yet Due)
-- Note: "Not Yet Due" = open_balance from invoices where days_past_due <= 0
WITH period_ar AS (
    SELECT
        year,
        SUM(CASE WHEN month_number = 1  THEN open_balance ELSE 0 END) AS jan_open_ar,
        SUM(CASE WHEN month_number = 12 THEN open_balance ELSE 0 END) AS dec_open_ar,
        SUM(CASE WHEN month_number = 12 AND is_overdue = 0
                 THEN open_balance ELSE 0 END)                          AS ending_ar_not_due
    FROM fact_ar_aging_monthly
    GROUP BY year
),
annual_invoiced AS (
    SELECT
        dd.year,
        SUM(si.total_invoice_amount) AS credit_sales
    FROM sales_invoices si
    JOIN dim_date dd ON si.invoice_date = dd.calendar_date
    GROUP BY dd.year
)
SELECT
    'KPI-19' AS kpi_id,
    pa.year,
    ROUND(pa.jan_open_ar, 2)                   AS opening_ar_inr,
    ROUND(ai.credit_sales, 2)                  AS credit_sales_inr,
    ROUND(pa.dec_open_ar, 2)                   AS ending_ar_inr,
    ROUND(pa.ending_ar_not_due, 2)             AS ending_ar_not_due_inr,
    -- Collections = Opening + Sales - Ending
    ROUND(pa.jan_open_ar + ai.credit_sales - pa.dec_open_ar, 2) AS collections_inr,
    -- Collectible = Opening + Sales - Ending Not Due
    ROUND(pa.jan_open_ar + ai.credit_sales - pa.ending_ar_not_due, 2) AS collectible_inr,
    ROUND(
        (pa.jan_open_ar + ai.credit_sales - pa.dec_open_ar) /
        NULLIF(pa.jan_open_ar + ai.credit_sales - pa.ending_ar_not_due, 0) * 100,
        2
    )                                           AS cei_pct
FROM period_ar pa
JOIN annual_invoiced ai ON pa.year = ai.year
ORDER BY pa.year;


-- ---------------------------------------------------------------------------
-- SECTION 6: SUPPLEMENTARY MANAGEMENT QUERIES
-- ---------------------------------------------------------------------------

-- Customer Contribution Analysis — top 20 customers by revenue (3-year)
SELECT
    customer_id,
    customer_name,
    customer_tier,
    customer_channel,
    customer_region,
    ROUND(SUM(net_taxable_amount), 2)                                                   AS net_revenue_inr,
    ROUND(SUM(quantity_kg), 2)                                                          AS total_qty_kg,
    COUNT(DISTINCT invoice_id)                                                          AS invoice_count,
    ROUND(SUM(net_taxable_amount) / NULLIF(COUNT(DISTINCT invoice_id), 0), 2)           AS avg_order_value,
    ROUND(SUM(net_taxable_amount - total_cogs_amount), 2)                               AS gross_profit_inr,
    ROUND(SUM(net_taxable_amount - total_cogs_amount) /
          NULLIF(SUM(net_taxable_amount), 0) * 100, 2)                                  AS gross_margin_pct
FROM fact_sales_item
GROUP BY customer_id, customer_name, customer_tier, customer_channel, customer_region
ORDER BY net_revenue_inr DESC
LIMIT 20;


-- SKU Performance Matrix — full 3-year view
SELECT
    sku_id,
    sku_code,
    product_name,
    grade_band,
    ROUND(SUM(quantity_kg), 2)                                                       AS total_qty_kg,
    ROUND(SUM(net_taxable_amount), 2)                                                 AS net_revenue_inr,
    ROUND(SUM(net_taxable_amount) / NULLIF(SUM(quantity_kg), 0), 2)                  AS asp_per_kg,
    ROUND(SUM(total_cogs_amount) / NULLIF(SUM(quantity_kg), 0), 2)                   AS avg_cogs_per_kg,
    ROUND(SUM(net_taxable_amount - total_cogs_amount), 2)                             AS gross_profit_inr,
    ROUND(SUM(net_taxable_amount - total_cogs_amount) /
          NULLIF(SUM(net_taxable_amount), 0) * 100, 2)                                AS gross_margin_pct,
    COUNT(DISTINCT invoice_id)                                                        AS invoice_count
FROM fact_sales_item
GROUP BY sku_id, sku_code, product_name, grade_band
ORDER BY net_revenue_inr DESC;


-- Channel Performance Summary
SELECT
    year,
    channel_group,
    customer_channel,
    COUNT(DISTINCT customer_id)                                                        AS active_customers,
    COUNT(DISTINCT invoice_id)                                                         AS invoice_count,
    ROUND(SUM(quantity_kg), 2)                                                         AS total_qty_kg,
    ROUND(SUM(net_taxable_amount), 2)                                                  AS net_revenue_inr,
    ROUND(SUM(net_taxable_amount - total_cogs_amount) /
          NULLIF(SUM(net_taxable_amount), 0) * 100, 2)                                 AS gross_margin_pct
FROM fact_sales_item
GROUP BY year, channel_group, customer_channel
ORDER BY year, net_revenue_inr DESC;


-- Supplier Performance Matrix
SELECT
    year,
    supplier_id,
    supplier_name,
    quality_band,
    COUNT(DISTINCT receipt_id)                                              AS receipt_count,
    ROUND(SUM(quantity_kg), 2)                                             AS qty_purchased_kg,
    ROUND(SUM(landed_cost_amount), 2)                                      AS landed_spend_inr,
    ROUND(SUM(landed_cost_amount) / NULLIF(SUM(quantity_kg), 0), 2)       AS avg_landed_cost_per_kg,
    ROUND(AVG(realized_lead_time_days), 1)                                 AS avg_lead_time_days,
    ROUND(SUM((base_unit_price - standard_cost_inr) * quantity_kg) /
          NULLIF(SUM(standard_cost_inr * quantity_kg), 0) * 100, 4)        AS ppv_pct
FROM fact_purchase_item
GROUP BY year, supplier_id, supplier_name, quality_band
ORDER BY year, landed_spend_inr DESC;


-- Seasonal Demand Pattern — monthly average over 3 years
SELECT
    month_number,
    month_name,
    COUNT(DISTINCT year)                                                   AS years_in_avg,
    ROUND(AVG(net_revenue), 2)                                             AS avg_monthly_revenue_inr,
    ROUND(AVG(total_qty_kg), 2)                                            AS avg_monthly_qty_kg,
    ROUND(AVG(gross_margin_ratio) * 100, 2)                                AS avg_gross_margin_pct,
    ROUND(AVG(CASE WHEN is_festive_peak = 1 THEN net_revenue END), 2)     AS avg_festive_revenue_inr
FROM v_monthly_sales_trend
GROUP BY month_number, month_name
ORDER BY month_number;

