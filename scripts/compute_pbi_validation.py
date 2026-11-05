import sqlite3
import pandas as pd

conn = sqlite3.connect('data/database/cashew_trade.db')

def q(sql):
    return pd.read_sql_query(sql, conn)

print("=" * 80)
print("COMPUTING POWER BI VALIDATION TIE-OUTS FROM SQLITE DATABASE")
print("=" * 80)

# 1. 3-Year Enterprise Totals
df_totals = q("""
SELECT 
    ROUND(SUM(net_taxable_amount), 2) AS net_revenue,
    ROUND(SUM(gross_amount), 2) AS gross_sales,
    ROUND(SUM(discount_amount), 2) AS discounts,
    ROUND(SUM(quantity_kg), 2) AS volume_kg,
    ROUND(SUM(quantity_kg) / 1000.0, 2) AS volume_mt,
    COUNT(DISTINCT invoice_id) AS distinct_invoices,
    COUNT(DISTINCT customer_id) AS active_customers,
    ROUND(SUM(net_taxable_amount) / SUM(quantity_kg), 2) AS asp_per_kg,
    ROUND(SUM(net_taxable_amount) / COUNT(DISTINCT invoice_id), 2) AS aov,
    ROUND(SUM(total_cogs_amount), 2) AS cogs,
    ROUND(SUM(line_gross_profit), 2) AS gross_profit,
    ROUND(SUM(line_gross_profit) / SUM(net_taxable_amount) * 100, 2) AS gross_margin_pct
FROM fact_sales_item
""")
print("\n--- 1. 3-Year Unfiltered Sales & Profitability ---")
print(df_totals.to_dict('records')[0])

# 2. Procurement Totals
df_proc = q("""
SELECT 
    ROUND(SUM(quantity_kg), 2) AS inward_qty_kg,
    ROUND(SUM(quantity_kg) / 1000.0, 2) AS inward_qty_mt,
    ROUND(SUM(base_amount), 2) AS base_spend,
    ROUND(SUM(allocated_freight), 2) AS freight,
    ROUND(SUM(allocated_handling), 2) AS handling,
    ROUND(SUM(landed_cost_amount), 2) AS landed_spend,
    ROUND(SUM(allocated_freight + allocated_handling) / SUM(base_amount) * 100, 4) AS logistics_burden_pct,
    ROUND(SUM((base_unit_price - standard_cost_inr) * quantity_kg) / SUM(standard_cost_inr * quantity_kg) * 100, 2) AS ppv_pct,
    COUNT(DISTINCT receipt_id) AS distinct_receipts,
    ROUND(AVG(realized_lead_time_days), 1) AS avg_lead_time
FROM fact_purchase_item
""")
print("\n--- 2. 3-Year Unfiltered Procurement ---")
print(df_proc.to_dict('records')[0])

# 3. Inventory Totals
df_inv = q("""
SELECT 
    COUNT(DISTINCT snapshot_date) AS total_days,
    ROUND(AVG(daily_val), 2) AS avg_daily_inventory_value,
    ROUND(MIN(daily_val), 2) AS min_daily_inventory_value,
    ROUND(MAX(daily_val), 2) AS max_daily_inventory_value,
    SUM(zero_stock_count) AS total_stockout_sku_days
FROM (
    SELECT 
        snapshot_date, 
        SUM(inventory_value) AS daily_val,
        SUM(CASE WHEN closing_stock_kg = 0 THEN 1 ELSE 0 END) AS zero_stock_count
    FROM fact_inventory_daily
    GROUP BY snapshot_date
)
""")
print("\n--- 3. 3-Year Daily Inventory Dynamics ---")
print(df_inv.to_dict('records')[0])

# 4. Fill Rate & Unmet Demand
df_fill = q("""
SELECT 
    ROUND(SUM(unmet_qty_kg), 2) AS unmet_kg,
    ROUND(SUM(unmet_qty_kg) / 1000.0, 2) AS unmet_mt,
    ROUND(SUM(opportunity_revenue_lost), 2) AS opp_lost_inr
FROM fact_unmet_demand
""")
print("\n--- 4. Unfulfilled Demand (Base Case) ---")
print(df_fill.to_dict('records')[0])

# 5. Accounts Receivable at 2024-12-31 and 2025-12-31
df_ar = q("""
SELECT 
    month_end_date,
    COUNT(*) AS open_invoices,
    ROUND(SUM(total_invoice_amount), 2) AS total_invoiced,
    ROUND(SUM(collected_to_date), 2) AS collected,
    ROUND(SUM(open_balance), 2) AS open_ar,
    ROUND(SUM(CASE WHEN days_past_due > 0 THEN open_balance ELSE 0 END), 2) AS overdue_ar,
    ROUND(SUM(CASE WHEN days_past_due > 0 THEN open_balance ELSE 0 END) / SUM(open_balance) * 100, 2) AS overdue_ratio_pct
FROM fact_ar_aging_monthly
WHERE month_end_date IN ('2024-12-31', '2025-12-31')
GROUP BY month_end_date
ORDER BY month_end_date
""")
print("\n--- 5. Month-End AR Snapshots ---")
print(df_ar.to_string(index=False))

# 6. Sliced by Year
df_years = q("""
SELECT 
    d.year,
    COUNT(DISTINCT f.invoice_id) AS invoices,
    ROUND(SUM(f.quantity_kg) / 1000.0, 2) AS volume_mt,
    ROUND(SUM(f.net_taxable_amount), 2) AS net_revenue,
    ROUND(SUM(f.total_cogs_amount), 2) AS cogs,
    ROUND(SUM(f.line_gross_profit), 2) AS gross_profit,
    ROUND(SUM(f.line_gross_profit) / SUM(f.net_taxable_amount) * 100, 2) AS gm_pct,
    ROUND(SUM(f.net_taxable_amount) / SUM(f.quantity_kg), 2) AS asp
FROM fact_sales_item f
JOIN dim_date d ON f.invoice_date = d.calendar_date
GROUP BY d.year
ORDER BY d.year
""")
print("\n--- 6. Yearly P&L Slices ---")
print(df_years.to_string(index=False))

# 7. Sliced by Channel
df_channel = q("""
SELECT 
    customer_channel,
    COUNT(DISTINCT invoice_id) AS invoices,
    ROUND(SUM(quantity_kg) / 1000.0, 2) AS volume_mt,
    ROUND(SUM(net_taxable_amount), 2) AS revenue,
    ROUND(SUM(line_gross_profit), 2) AS gross_profit,
    ROUND(SUM(line_gross_profit) / SUM(net_taxable_amount) * 100, 2) AS gm_pct
FROM fact_sales_item
GROUP BY customer_channel
ORDER BY revenue DESC
""")
print("\n--- 7. Channel Slices ---")
print(df_channel.to_string(index=False))

