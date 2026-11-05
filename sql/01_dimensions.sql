-- =============================================================================
-- FILE: sql/01_dimensions.sql
-- PROJECT: Cashew Trade Intelligence -- Konkan Kernel Traders
-- PURPOSE: Analytical Dimension Views for the Star Schema
--          Wraps OLTP master tables as clean, enriched dimensions with
--          no joins required in downstream fact queries.
--
-- DISCLAIMER: All data is SYNTHETIC and generated for portfolio demonstration.
--
-- Views created:
--   dim_product   -- Product/SKU dimension with pricing & margin metadata
--   dim_customer  -- Customer dimension with channel, tier & geography
--   dim_supplier  -- Supplier dimension with procurement metadata
-- =============================================================================

-- ---------------------------------------------------------------------------
-- 1. dim_product
--    Source: products (OLTP master)
--    Added columns: grade_band (grouping for visuals), margin_band
-- ---------------------------------------------------------------------------
DROP VIEW IF EXISTS dim_product;
CREATE VIEW dim_product AS
SELECT
    p.sku_id,
    p.sku_code,
    p.product_name,
    p.grade_code,
    p.grade_category,
    p.kernel_type,
    p.count_per_pound_min,
    p.count_per_pound_max,
    p.packaging_type,
    p.unit_weight_kg,
    p.standard_cost_inr,
    p.base_list_price_inr,
    p.target_margin_pct,
    p.gst_rate_pct,
    p.hsn_code,
    p.reorder_level_kg,
    p.safety_stock_kg,
    p.is_active,
    -- Derived: catalogue absolute margin at list price (ex-GST)
    ROUND(p.base_list_price_inr - p.standard_cost_inr, 2)                       AS list_gross_profit_inr,
    ROUND((p.base_list_price_inr - p.standard_cost_inr) / p.base_list_price_inr, 4) AS list_margin_ratio,
    -- Grade band for visual grouping
    CASE
        WHEN p.grade_code IN ('W180','W210')          THEN 'Premium Whole'
        WHEN p.grade_code IN ('W240','W320')          THEN 'Standard Whole'
        WHEN p.grade_code IN ('W450','SW')            THEN 'Economy Whole'
        WHEN p.grade_code IN ('JH','LWP','BB','SP')   THEN 'Brokens & Splits'
        WHEN p.grade_code IN ('MW','WP')              THEN 'Value-Added Processed'
        ELSE 'Other'
    END                                                                           AS grade_band,
    -- Price tier label
    CASE
        WHEN p.base_list_price_inr >= 900  THEN 'High Value'
        WHEN p.base_list_price_inr >= 650  THEN 'Mid Value'
        ELSE 'Economy'
    END                                                                           AS price_tier
FROM products p;


-- ---------------------------------------------------------------------------
-- 2. dim_customer
--    Source: customers JOIN geography
-- ---------------------------------------------------------------------------
DROP VIEW IF EXISTS dim_customer;
CREATE VIEW dim_customer AS
SELECT
    c.customer_id,
    c.customer_name,
    c.trade_name,
    c.customer_channel,
    c.customer_tier,
    c.contact_person,
    c.phone_number,
    c.email,
    c.city,
    c.state,
    c.state_code,
    c.pincode,
    c.gstin,
    c.credit_limit_inr,
    c.credit_terms_days,
    c.phone_missing_flag,
    c.email_missing_flag,
    c.is_active,
    -- Geography enrichment
    g.district,
    g.region,
    g.distance_from_hub_km,
    g.logistics_tier,
    -- GST supply type (intra-state: MH seller = MH buyer)
    CASE WHEN c.state_code = 'MH' THEN 'Intra-State' ELSE 'Inter-State' END AS gst_supply_type,
    -- Channel label for visual grouping
    CASE c.customer_channel
        WHEN 'Retail Shop'                THEN 'Retail'
        WHEN 'Wholesaler / Distributor'   THEN 'Wholesale'
        WHEN 'Bakery / Confectionery'     THEN 'Food Service'
        WHEN 'Hotel / Restaurant'         THEN 'Food Service'
        WHEN 'Food Manufacturer'          THEN 'Industrial'
        ELSE c.customer_channel
    END                                                                           AS channel_group
FROM customers c
JOIN geography g ON c.city_id = g.city_id;


-- ---------------------------------------------------------------------------
-- 3. dim_supplier
--    Source: suppliers JOIN geography
-- ---------------------------------------------------------------------------
DROP VIEW IF EXISTS dim_supplier;
CREATE VIEW dim_supplier AS
SELECT
    s.supplier_id,
    s.supplier_name,
    s.supplier_type,
    s.contact_person,
    s.phone_number,
    s.email,
    s.city,
    s.state,
    s.state_code,
    s.gstin,
    s.lead_time_days,
    s.payment_terms_days,
    s.quality_rating,
    s.is_active,
    -- Geography enrichment
    g.district,
    g.region,
    g.distance_from_hub_km,
    g.logistics_tier,
    -- Supplier performance band
    CASE
        WHEN s.quality_rating >= 4.5 THEN 'Preferred'
        WHEN s.quality_rating >= 3.8 THEN 'Approved'
        ELSE 'Conditional'
    END                                                                           AS quality_band,
    -- Lead-time band for analysis
    CASE
        WHEN s.lead_time_days <= 3  THEN 'Quick (<= 3d)'
        WHEN s.lead_time_days <= 7  THEN 'Standard (4-7d)'
        ELSE 'Long (> 7d)'
    END                                                                           AS lead_time_band
FROM suppliers s
JOIN geography g ON s.city_id = g.city_id;

