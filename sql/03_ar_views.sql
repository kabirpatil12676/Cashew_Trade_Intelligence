-- =============================================================================
-- FILE: sql/03_ar_views.sql
-- PROJECT: Cashew Trade Intelligence -- Konkan Kernel Traders
-- PURPOSE: Accounts Receivable analytical views with historical reconstruction
--
-- DISCLAIMER: All data is SYNTHETIC and generated for portfolio demonstration.
--
-- Design principle:
--   stored columns (current_balance_amount, current_payment_status) on
--   sales_invoices reflect the TERMINAL state of the data (end of 2025).
--   For any historical as-of date T, we reconstruct the open balance by:
--     open_balance(T) = total_invoice_amount
--                       - SUM(allocated_amount WHERE allocation_date <= T)
--   This is the only mathematically correct approach for historical DSO/aging.
--
-- Views created:
--   v_as_of_ar_detail       -- CTE-based as-of AR per invoice; parameterized
--                              via the literal date in the WHERE clause
--   fact_ar_aging_monthly   -- Month-end AR snapshot for every invoice,
--                              across all 36 months; supports Power BI
--                              date-slicer driven DSO and aging analysis
-- =============================================================================


-- ---------------------------------------------------------------------------
-- 1. v_as_of_ar_detail  (as of a fixed reference date — 2025-12-31 by default)
--    To evaluate at a different as-of date, replace '2025-12-31' throughout
--    this view definition, or use the fact_ar_aging_monthly table in Power BI
--    which covers every month-end automatically.
--
--    Returns one row per invoice that had any outstanding balance on the
--    as-of date (invoices issued on or before as-of date).
-- ---------------------------------------------------------------------------
DROP VIEW IF EXISTS v_as_of_ar_detail;
CREATE VIEW v_as_of_ar_detail AS
WITH as_of_date AS (
    -- Single-row CTE so the date literal is defined in one place only
    SELECT '2025-12-31' AS ref_date
),
payments_to_date AS (
    -- Sum all allocations settled ON OR BEFORE the reference date
    SELECT
        pa.invoice_id,
        COALESCE(SUM(pa.allocated_amount), 0.0)   AS collected_to_date
    FROM payment_allocations pa, as_of_date aod
    WHERE pa.allocation_date <= aod.ref_date
    GROUP BY pa.invoice_id
),
invoice_balance AS (
    SELECT
        si.invoice_id,
        si.invoice_number,
        si.customer_id,
        si.invoice_date,
        si.due_date,
        si.payment_terms_days,
        si.total_invoice_amount,
        si.net_taxable_amount                                           AS revenue_ex_gst,
        si.total_gst_amount,
        COALESCE(ptd.collected_to_date, 0.0)                           AS collected_to_date,
        ROUND(si.total_invoice_amount - COALESCE(ptd.collected_to_date, 0.0), 2) AS open_balance,
        aod.ref_date
    FROM sales_invoices si
    LEFT JOIN payments_to_date ptd ON si.invoice_id = ptd.invoice_id
    CROSS JOIN as_of_date aod
    -- Only include invoices issued on or before the reference date
    WHERE si.invoice_date <= aod.ref_date
)
SELECT
    ib.invoice_id,
    ib.invoice_number,
    ib.customer_id,
    -- Customer enrichment
    c.customer_name,
    c.customer_tier,
    c.customer_channel,
    c.channel_group,
    c.state             AS customer_state,
    c.state_code        AS customer_state_code,
    c.gst_supply_type,
    c.credit_terms_days,
    -- Invoice dates
    ib.invoice_date,
    ib.due_date,
    ib.payment_terms_days,
    ib.ref_date         AS as_of_date,
    -- AR amounts
    ib.total_invoice_amount,
    ib.revenue_ex_gst,
    ib.total_gst_amount,
    ib.collected_to_date,
    ib.open_balance,
    -- Aging dimensions (computed at as-of date)
    CAST(julianday(ib.ref_date) - julianday(ib.invoice_date) AS INTEGER) AS invoice_age_days,
    CAST(julianday(ib.ref_date) - julianday(ib.due_date)     AS INTEGER) AS days_past_due,
    -- Aging bucket
    CASE
        WHEN ib.open_balance <= 0 THEN 'Paid'
        WHEN julianday(ib.ref_date) - julianday(ib.due_date) <= 0  THEN 'Current (Not Due)'
        WHEN julianday(ib.ref_date) - julianday(ib.due_date) <= 30 THEN '1-30 Days Overdue'
        WHEN julianday(ib.ref_date) - julianday(ib.due_date) <= 60 THEN '31-60 Days Overdue'
        WHEN julianday(ib.ref_date) - julianday(ib.due_date) <= 90 THEN '61-90 Days Overdue'
        ELSE 'Over 90 Days Overdue'
    END                                                                 AS aging_bucket,
    -- Payment status derived at as-of date (not from stored column)
    CASE
        WHEN ib.open_balance <= 0                                     THEN 'Paid'
        WHEN ib.collected_to_date > 0                                 THEN 'Partial'
        ELSE 'Unpaid'
    END                                                                 AS as_of_payment_status,
    -- Is overdue flag
    CASE
        WHEN ib.open_balance > 0
         AND julianday(ib.ref_date) - julianday(ib.due_date) > 0     THEN 1
        ELSE 0
    END                                                                 AS is_overdue
FROM invoice_balance ib
JOIN dim_customer c ON ib.customer_id = c.customer_id
WHERE ib.open_balance > 0.01;   -- Only open invoices (tolerance for float rounding)


-- ---------------------------------------------------------------------------
-- 2. fact_ar_aging_monthly
--    Grain: (month_end_date × invoice_id) — one row per invoice per month-end
--    for every month-end where the invoice had a non-zero open balance.
--
--    This powers Power BI time-intelligence (DSO slider, aging waterfall,
--    overdue trend) without requiring a parameterized view or DAX variable
--    injection — the slicer simply filters month_end_date.
--
--    Performance note: covers 36 month-ends × up to 2,925 invoices.
--    Result set: typically 15,000–30,000 rows — well within SQLite capacity.
-- ---------------------------------------------------------------------------
DROP VIEW IF EXISTS fact_ar_aging_monthly;
CREATE VIEW fact_ar_aging_monthly AS
WITH month_ends AS (
    SELECT
        MAX(calendar_date) AS month_end_date,
        year,
        month_number,
        month_name,
        month_year,
        fiscal_year,
        fiscal_quarter
    FROM dim_date
    GROUP BY year, month_number
),
payments_cumulative AS (
    -- Running sum of allocations per invoice up to each month-end
    SELECT
        pa.invoice_id,
        me.month_end_date,
        SUM(pa.allocated_amount) AS collected_to_month_end
    FROM payment_allocations pa
    JOIN month_ends me ON pa.allocation_date <= me.month_end_date
    GROUP BY pa.invoice_id, me.month_end_date
),
invoice_monthly_balance AS (
    SELECT
        si.invoice_id,
        si.invoice_number,
        si.customer_id,
        si.invoice_date,
        si.due_date,
        si.payment_terms_days,
        si.total_invoice_amount,
        si.net_taxable_amount               AS revenue_ex_gst,
        me.month_end_date,
        me.year,
        me.month_number,
        me.month_name,
        me.month_year,
        me.fiscal_year,
        me.fiscal_quarter,
        COALESCE(pc.collected_to_month_end, 0.0)                                             AS collected_to_date,
        ROUND(si.total_invoice_amount - COALESCE(pc.collected_to_month_end, 0.0), 2)         AS open_balance,
        CAST(julianday(me.month_end_date) - julianday(si.invoice_date) AS INTEGER)            AS invoice_age_days,
        CAST(julianday(me.month_end_date) - julianday(si.due_date)     AS INTEGER)            AS days_past_due
    FROM sales_invoices si
    JOIN month_ends me ON si.invoice_date <= me.month_end_date
    LEFT JOIN payments_cumulative pc
           ON si.invoice_id = pc.invoice_id
          AND pc.month_end_date = me.month_end_date
)
SELECT
    imb.invoice_id,
    imb.invoice_number,
    imb.customer_id,
    -- Customer enrichment
    c.customer_name,
    c.customer_tier,
    c.customer_channel,
    c.channel_group,
    c.state             AS customer_state,
    c.state_code        AS customer_state_code,
    c.credit_terms_days,
    -- Invoice dates
    imb.invoice_date,
    imb.due_date,
    imb.payment_terms_days,
    -- Month-end snapshot dimensions
    imb.month_end_date,
    imb.year,
    imb.month_number,
    imb.month_name,
    imb.month_year,
    imb.fiscal_year,
    imb.fiscal_quarter,
    -- AR balances
    imb.total_invoice_amount,
    imb.revenue_ex_gst,
    imb.collected_to_date,
    imb.open_balance,
    imb.invoice_age_days,
    imb.days_past_due,
    -- Aging bucket (at month-end)
    CASE
        WHEN imb.open_balance <= 0.01                THEN 'Paid'
        WHEN imb.days_past_due <= 0                  THEN 'Current (Not Due)'
        WHEN imb.days_past_due <= 30                 THEN '1-30 Days Overdue'
        WHEN imb.days_past_due <= 60                 THEN '31-60 Days Overdue'
        WHEN imb.days_past_due <= 90                 THEN '61-90 Days Overdue'
        ELSE 'Over 90 Days Overdue'
    END                                              AS aging_bucket,
    -- Payment status at month-end
    CASE
        WHEN imb.open_balance <= 0.01                THEN 'Paid'
        WHEN imb.collected_to_date > 0               THEN 'Partial'
        ELSE 'Unpaid'
    END                                              AS as_of_payment_status,
    -- Flags
    CASE WHEN imb.open_balance > 0.01
          AND imb.days_past_due > 0                  THEN 1 ELSE 0 END AS is_overdue,
    CASE WHEN imb.open_balance > 0.01                THEN 1 ELSE 0 END AS has_open_balance
FROM invoice_monthly_balance imb
JOIN dim_customer c ON imb.customer_id = c.customer_id
-- Only include rows where the invoice has an open balance (reduces row count significantly)
WHERE imb.open_balance > 0.01;

