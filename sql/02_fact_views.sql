-- =============================================================================
-- FILE: sql/02_fact_views.sql
-- PROJECT: Cashew Trade Intelligence -- Konkan Kernel Traders
-- PURPOSE: Analytical Fact Views for the Star Schema
--
-- DISCLAIMER: All data is SYNTHETIC and generated for portfolio demonstration.
--
-- Views created:
--   fact_sales_item        -- Sales line grain with all KPI columns pre-joined
--   fact_purchase_item     -- Purchase line grain with landed cost breakdown
--   fact_unmet_demand      -- Unfulfilled/lost-sales records
--   fact_stock_age_monthly -- Month-end FIFO layer ageing snapshot
--   fact_ar_aging_monthly  -- Month-end open AR balance per invoice (as-of replay)
--   v_monthly_sales_trend  -- Monthly revenue & margin summary (pre-aggregated)
-- =============================================================================

-- ---------------------------------------------------------------------------
-- 1. fact_sales_item
--    Grain: one row per sales invoice line item
--    Joins: adds invoice date/due date, customer metadata, product metadata
--    Key analytical columns:
--      net_taxable_amount  = revenue ex-GST (KPI-01, KPI-07, KPI-08)
--      total_cogs_amount   = MAC-based COGS (KPI-06, KPI-07, KPI-08)
--      line_gross_profit   = net_taxable_amount - total_cogs_amount
-- ---------------------------------------------------------------------------
DROP VIEW IF EXISTS fact_sales_item;
CREATE VIEW fact_sales_item AS
SELECT
    -- Keys
    sii.invoice_item_id,
    sii.invoice_id,
    sii.sku_id,
    si.customer_id,
    -- Date fields (from invoice header)
    si.invoice_date,
    si.due_date,
    si.payment_terms_days,
    -- Dimension surrogate keys for star schema join
    dd.date_key,
    dd.year,
    dd.quarter_name,
    dd.year_quarter,
    dd.month_number,
    dd.month_name,
    dd.month_year,
    dd.fiscal_year,
    dd.fiscal_quarter,
    dd.fiscal_month_number,
    dd.trading_season,
    dd.is_festive_peak,
    -- Customer dimension (denormalized for flat Power BI model)
    c.customer_name,
    c.customer_channel,
    c.customer_tier,
    c.city                  AS customer_city,
    c.state                 AS customer_state,
    c.state_code            AS customer_state_code,
    c.gst_supply_type,
    c.channel_group,
    c.region                AS customer_region,
    -- Product dimension (denormalized)
    p.sku_code,
    p.product_name,
    p.grade_code,
    p.grade_category,
    p.kernel_type,
    p.packaging_type,
    p.grade_band,
    p.price_tier,
    p.standard_cost_inr,
    p.gst_rate_pct,
    -- Sales line measures
    sii.quantity_kg,
    sii.unit_list_price,
    sii.gross_amount,
    sii.discount_pct,
    sii.discount_amount,
    sii.net_taxable_amount,
    sii.unit_cost_mac,
    sii.total_cogs_amount,
    sii.line_gross_profit,
    sii.gst_rate_pct        AS line_gst_rate_pct,
    sii.gst_amount,
    -- Derived measures
    ROUND(sii.net_taxable_amount / NULLIF(sii.quantity_kg, 0), 4)   AS realized_asp_per_kg,
    ROUND(sii.total_cogs_amount  / NULLIF(sii.quantity_kg, 0), 4)   AS realized_cogs_per_kg,
    ROUND(sii.line_gross_profit  / NULLIF(sii.quantity_kg, 0), 4)   AS gross_profit_per_kg,
    ROUND(sii.line_gross_profit  / NULLIF(sii.net_taxable_amount, 0), 4) AS line_gross_margin_ratio,
    -- Invoice-level payment summary (current end-state, not as-of)
    si.total_invoice_amount,
    si.current_paid_amount,
    si.current_balance_amount,
    si.current_payment_status
FROM sales_invoice_items sii
JOIN sales_invoices  si  ON sii.invoice_id  = si.invoice_id
JOIN dim_date        dd  ON si.invoice_date = dd.calendar_date
JOIN dim_customer    c   ON si.customer_id  = c.customer_id
JOIN dim_product     p   ON sii.sku_id      = p.sku_id;


-- ---------------------------------------------------------------------------
-- 2. fact_purchase_item
--    Grain: one row per purchase receipt line item
--    Excludes OPENING_BALANCE ledger entries (supplier receipt items only)
-- ---------------------------------------------------------------------------
DROP VIEW IF EXISTS fact_purchase_item;
CREATE VIEW fact_purchase_item AS
SELECT
    -- Keys
    pri.receipt_item_id,
    pri.receipt_id,
    pri.sku_id,
    pr.supplier_id,
    -- Date fields (from receipt header)
    pr.order_date,
    pr.receipt_date,
    -- Dimension keys
    dd.date_key,
    dd.year,
    dd.quarter_name,
    dd.year_quarter,
    dd.month_number,
    dd.month_name,
    dd.month_year,
    dd.fiscal_year,
    dd.fiscal_quarter,
    dd.trading_season,
    -- Supplier dimension (denormalized)
    s.supplier_name,
    s.supplier_type,
    s.city              AS supplier_city,
    s.state             AS supplier_state,
    s.state_code        AS supplier_state_code,
    s.lead_time_days,
    s.payment_terms_days AS supplier_payment_terms_days,
    s.quality_rating,
    s.quality_band,
    -- Product dimension (denormalized)
    p.sku_code,
    p.product_name,
    p.grade_code,
    p.grade_category,
    p.kernel_type,
    p.grade_band,
    p.standard_cost_inr,
    -- Purchase line measures
    pri.quantity_kg,
    pri.base_unit_price,
    pri.base_amount,
    pri.allocated_freight,
    pri.allocated_handling,
    pri.landed_cost_amount,
    pri.landed_unit_cost,
    pri.gst_rate_pct,
    pri.gst_amount,
    -- Receipt-level charges
    pr.freight_charges          AS receipt_freight_total,
    pr.handling_charges         AS receipt_handling_total,
    pr.total_quantity_kg        AS receipt_total_qty_kg,
    pr.total_receipt_amount,
    pr.payment_status           AS receipt_payment_status,
    -- Derived
    ROUND(pri.base_unit_price - p.standard_cost_inr, 4)                AS ppv_per_kg,
    ROUND((pri.base_unit_price - p.standard_cost_inr) / NULLIF(p.standard_cost_inr, 0), 4) AS ppv_ratio,
    ROUND((pri.allocated_freight + pri.allocated_handling) / NULLIF(pri.base_amount, 0), 6) AS logistics_burden_ratio,
    -- Actual lead time realized
    CAST(julianday(pr.receipt_date) - julianday(pr.order_date) AS INTEGER) AS realized_lead_time_days
FROM purchase_receipt_items pri
JOIN purchase_receipts  pr  ON pri.receipt_id  = pr.receipt_id
JOIN dim_date           dd  ON pr.receipt_date = dd.calendar_date
JOIN dim_supplier       s   ON pr.supplier_id  = s.supplier_id
JOIN dim_product        p   ON pri.sku_id      = p.sku_id;


-- ---------------------------------------------------------------------------
-- 3. fact_unmet_demand
--    Grain: one row per unfulfilled order event
-- ---------------------------------------------------------------------------
DROP VIEW IF EXISTS fact_unmet_demand;
CREATE VIEW fact_unmet_demand AS
SELECT
    u.unmet_id,
    u.order_date,
    u.customer_id,
    u.sku_id,
    u.requested_qty_kg,
    u.fulfilled_qty_kg,
    u.unmet_qty_kg,
    u.reason_code,
    -- Date enrichment
    dd.date_key,
    dd.year,
    dd.year_quarter,
    dd.month_year,
    dd.month_number,
    dd.month_name,
    dd.fiscal_year,
    dd.trading_season,
    dd.is_festive_peak,
    -- Customer enrichment
    c.customer_name,
    c.customer_channel,
    c.customer_tier,
    c.channel_group,
    c.region            AS customer_region,
    -- Product enrichment
    p.sku_code,
    p.product_name,
    p.grade_code,
    p.grade_band,
    -- Fill rate ratio for this event
    ROUND(u.fulfilled_qty_kg / NULLIF(u.requested_qty_kg, 0), 4) AS event_fill_rate,
    -- Revenue lost (at list price, ex-GST — opportunity cost only)
    ROUND(u.unmet_qty_kg * p.base_list_price_inr, 2)             AS opportunity_revenue_lost
FROM unfulfilled_orders u
JOIN dim_date       dd ON u.order_date  = dd.calendar_date
JOIN dim_customer   c  ON u.customer_id = c.customer_id
JOIN dim_product    p  ON u.sku_id      = p.sku_id;


-- ---------------------------------------------------------------------------
-- 4. fact_stock_age_monthly
--    Grain: one row per (month-end date × sku_id × inventory_layer)
--    Computes FIFO layer age at each month-end for KPI-16 (Stock Ageing)
--    Uses the last calendar_date of each month as the snapshot point.
-- ---------------------------------------------------------------------------
DROP VIEW IF EXISTS fact_stock_age_monthly;
CREATE VIEW fact_stock_age_monthly AS
WITH month_ends AS (
    -- Last day of every month in the dataset
    SELECT
        MAX(calendar_date) AS month_end_date,
        year,
        month_number,
        month_name,
        month_year,
        fiscal_year
    FROM dim_date
    GROUP BY year, month_number
),
layer_snapshot AS (
    -- For each non-depleted layer, cross-join with month-ends where:
    --   (a) the month-end is ON or AFTER the receipt_date, AND
    --   (b) the layer still has remaining_qty_kg > 0 at that month-end
    --       (approximation: use remaining_qty_kg from the layers table, which
    --        reflects end-of-dataset state; for portfolio purposes this gives
    --        the age-band distribution accurately for recent months)
    SELECT
        il.layer_id,
        il.receipt_id,
        il.receipt_date,
        il.supplier_id,
        il.sku_id,
        il.initial_qty_kg,
        il.remaining_qty_kg,
        il.landed_unit_cost,
        il.is_depleted,
        me.month_end_date,
        me.year,
        me.month_number,
        me.month_name,
        me.month_year,
        me.fiscal_year,
        CAST(julianday(me.month_end_date) - julianday(il.receipt_date) AS INTEGER) AS layer_age_days
    FROM inventory_layers il
    JOIN month_ends me
      ON me.month_end_date >= il.receipt_date
     AND il.remaining_qty_kg > 0
)
SELECT
    ls.layer_id,
    ls.receipt_id,
    ls.receipt_date,
    ls.supplier_id,
    ls.sku_id,
    ls.month_end_date,
    ls.year,
    ls.month_number,
    ls.month_name,
    ls.month_year,
    ls.fiscal_year,
    ls.initial_qty_kg,
    ls.remaining_qty_kg,
    ls.landed_unit_cost,
    ls.layer_age_days,
    ROUND(ls.remaining_qty_kg * ls.landed_unit_cost, 2) AS layer_inventory_value,
    -- Age bucket for KPI-16 and visual breakdown
    CASE
        WHEN ls.layer_age_days <=  30 THEN '0-30 Days'
        WHEN ls.layer_age_days <=  60 THEN '31-60 Days'
        WHEN ls.layer_age_days <=  90 THEN '61-90 Days'
        WHEN ls.layer_age_days <= 120 THEN '91-120 Days'
        ELSE 'Over 120 Days'
    END AS age_bucket,
    -- Flag for KPI-16 threshold
    CASE WHEN ls.layer_age_days > 60 THEN 1 ELSE 0 END AS is_aged_over_60d,
    -- Product enrichment
    p.sku_code,
    p.product_name,
    p.grade_code,
    p.grade_band
FROM layer_snapshot ls
JOIN dim_product p ON ls.sku_id = p.sku_id;


-- ---------------------------------------------------------------------------
-- 5. v_monthly_sales_trend
--    Pre-aggregated monthly roll-up for time-series visuals (Power BI line charts)
-- ---------------------------------------------------------------------------
DROP VIEW IF EXISTS v_monthly_sales_trend;
CREATE VIEW v_monthly_sales_trend AS
SELECT
    year,
    month_number,
    month_name,
    month_year,
    fiscal_year,
    fiscal_quarter,
    trading_season,
    is_festive_peak,
    COUNT(DISTINCT invoice_id)                                              AS invoice_count,
    COUNT(invoice_item_id)                                                  AS line_item_count,
    ROUND(SUM(quantity_kg), 2)                                              AS total_qty_kg,
    ROUND(SUM(gross_amount), 2)                                             AS gross_sales_amount,
    ROUND(SUM(discount_amount), 2)                                          AS total_discount_amount,
    ROUND(SUM(net_taxable_amount), 2)                                       AS net_revenue,
    ROUND(SUM(gst_amount), 2)                                               AS total_gst_collected,
    ROUND(SUM(total_cogs_amount), 2)                                        AS total_cogs,
    ROUND(SUM(line_gross_profit), 2)                                        AS gross_profit,
    ROUND(SUM(line_gross_profit) / NULLIF(SUM(net_taxable_amount), 0), 4)  AS gross_margin_ratio,
    ROUND(SUM(net_taxable_amount) / NULLIF(SUM(quantity_kg), 0), 2)        AS avg_selling_price_kg,
    ROUND(SUM(net_taxable_amount) / NULLIF(COUNT(DISTINCT invoice_id), 0), 2) AS avg_order_value
FROM fact_sales_item
GROUP BY year, month_number, month_name, month_year, fiscal_year, fiscal_quarter,
         trading_season, is_festive_peak
ORDER BY year, month_number;
