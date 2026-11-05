"""
run_phase2.py
=============
Phase 2 Orchestrator — Cashew Trade Intelligence.

Steps:
  1. Build all SQL analytical views (dimensions, facts, AR).
  2. Execute all 19 KPI queries and produce a formatted KPI report.
  3. Write the KPI report to reports/phase2_kpi_report.md.

Usage:
    python run_phase2.py

Prerequisites:
    - Phase 1 must have been run first (python run_phase1.py)
    - Database must exist at data/database/cashew_trade.db

DISCLAIMER: All data is SYNTHETIC and generated for portfolio demonstration.
"""

from __future__ import annotations

import logging
import sqlite3
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent
DB_PATH      = PROJECT_ROOT / "data" / "database" / "cashew_trade.db"
REPORT_PATH  = PROJECT_ROOT / "reports" / "phase2_kpi_report.md"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Step 1 — Build Views
# ---------------------------------------------------------------------------
def step1_build_views() -> None:
    log.info("=" * 60)
    log.info("STEP 1 — Building SQL analytical views …")
    log.info("=" * 60)
    from src.database.build_views import main as build_views_main
    build_views_main()


# ---------------------------------------------------------------------------
# Step 2 — Execute KPI Queries
# ---------------------------------------------------------------------------
def _fetch(conn: sqlite3.Connection, sql: str) -> list[tuple]:
    return conn.execute(sql).fetchall()


def step2_run_kpi_queries(conn: sqlite3.Connection) -> dict:
    """Execute KPI queries and collect results."""
    log.info("=" * 60)
    log.info("STEP 2 — Executing all 19 KPI queries …")
    log.info("=" * 60)

    results: dict = {}

    # KPI-01: Net Revenue annual
    results["KPI-01"] = _fetch(conn, """
        SELECT year,
               COUNT(DISTINCT invoice_id)             AS invoices,
               ROUND(SUM(net_taxable_amount), 2)      AS net_revenue,
               ROUND(SUM(gross_amount), 2)             AS gross_sales,
               ROUND(SUM(discount_amount), 2)          AS total_discounts
        FROM fact_sales_item GROUP BY year ORDER BY year
    """)

    # KPI-02: Volume
    results["KPI-02"] = _fetch(conn, """
        SELECT year,
               ROUND(SUM(quantity_kg), 2) AS total_kg,
               ROUND(SUM(quantity_kg)/1000.0, 3) AS total_mt
        FROM fact_sales_item GROUP BY year ORDER BY year
    """)

    # KPI-03: ASP by grade band
    results["KPI-03"] = _fetch(conn, """
        SELECT year, grade_band,
               ROUND(SUM(net_taxable_amount)/NULLIF(SUM(quantity_kg),0), 2) AS asp_per_kg
        FROM fact_sales_item GROUP BY year, grade_band ORDER BY year, asp_per_kg DESC
    """)

    # KPI-04: AOV by tier
    results["KPI-04"] = _fetch(conn, """
        SELECT year, customer_tier,
               COUNT(DISTINCT invoice_id) AS invoices,
               ROUND(SUM(net_taxable_amount)/NULLIF(COUNT(DISTINCT invoice_id),0), 2) AS aov
        FROM fact_sales_item GROUP BY year, customer_tier ORDER BY year, aov DESC
    """)

    # KPI-05: YoY Growth
    results["KPI-05"] = _fetch(conn, """
        WITH ar AS (
            SELECT year, SUM(net_taxable_amount) AS rev FROM fact_sales_item GROUP BY year
        )
        SELECT year, ROUND(rev,2) AS revenue,
               ROUND(LAG(rev) OVER (ORDER BY year), 2) AS prior_revenue,
               ROUND((rev - LAG(rev) OVER (ORDER BY year))/
                     NULLIF(LAG(rev) OVER (ORDER BY year),0)*100, 2) AS yoy_pct
        FROM ar ORDER BY year
    """)

    # KPI-06 + KPI-07 + KPI-08: P&L summary
    results["KPI-PNL"] = _fetch(conn, """
        SELECT year,
               ROUND(SUM(net_taxable_amount), 2)                               AS net_revenue,
               ROUND(SUM(total_cogs_amount), 2)                                AS cogs,
               ROUND(SUM(net_taxable_amount - total_cogs_amount), 2)           AS gross_profit,
               ROUND(SUM(total_cogs_amount)/NULLIF(SUM(net_taxable_amount),0)*100, 2) AS cogs_pct,
               ROUND(SUM(net_taxable_amount - total_cogs_amount)/
                     NULLIF(SUM(net_taxable_amount),0)*100, 2)                 AS gm_pct
        FROM fact_sales_item GROUP BY year ORDER BY year
    """)

    # KPI-09: GP per kg by SKU
    results["KPI-09"] = _fetch(conn, """
        SELECT sku_code, product_name, grade_band,
               ROUND(SUM(quantity_kg),2) AS total_kg,
               ROUND(SUM(net_taxable_amount-total_cogs_amount)/NULLIF(SUM(quantity_kg),0),2) AS gp_per_kg,
               ROUND(SUM(net_taxable_amount-total_cogs_amount)/NULLIF(SUM(net_taxable_amount),0)*100,2) AS gm_pct
        FROM fact_sales_item
        GROUP BY sku_code, product_name, grade_band
        ORDER BY gp_per_kg DESC
    """)

    # KPI-10 + KPI-11: Procurement
    results["KPI-PROC"] = _fetch(conn, """
        SELECT year,
               ROUND(SUM(quantity_kg),2)                                      AS qty_kg,
               ROUND(SUM(base_amount),2)                                      AS base_spend,
               ROUND(SUM(allocated_freight+allocated_handling),2)             AS logistics_cost,
               ROUND(SUM(landed_cost_amount),2)                               AS landed_spend,
               ROUND(SUM(allocated_freight+allocated_handling)/
                     NULLIF(SUM(base_amount),0)*100, 4)                       AS logistics_burden_pct
        FROM fact_purchase_item GROUP BY year ORDER BY year
    """)

    # KPI-12: PPV
    results["KPI-12"] = _fetch(conn, """
        SELECT year, grade_band,
               ROUND(SUM((base_unit_price-standard_cost_inr)*quantity_kg)/
                     NULLIF(SUM(standard_cost_inr*quantity_kg),0)*100, 4) AS ppv_pct
        FROM fact_purchase_item GROUP BY year, grade_band ORDER BY year, ABS(ppv_pct) DESC
    """)

    # KPI-13 + KPI-14: Turnover & DSI
    # IMPORTANT: Must SUM all SKUs per day first, THEN average across days
    # (otherwise AVG is taken across SKU-day rows, producing incorrect low values)
    results["KPI-TURNOVER"] = _fetch(conn, """
        WITH daily_portfolio AS (
            -- Step 1: Aggregate all SKUs to get the portfolio inventory value per day
            SELECT
                fid.snapshot_date,
                dd.year,
                SUM(fid.closing_stock_kg * fid.unit_cost_mac) AS daily_portfolio_value
            FROM fact_inventory_daily fid
            JOIN dim_date dd ON fid.snapshot_date = dd.calendar_date
            GROUP BY fid.snapshot_date, dd.year
        ),
        di AS (
            -- Step 2: Average daily portfolio values within each year
            SELECT
                year,
                COUNT(DISTINCT snapshot_date)    AS d,
                AVG(daily_portfolio_value)        AS avg_daily_inv
            FROM daily_portfolio
            GROUP BY year
        ),
        cg AS (SELECT year, SUM(total_cogs_amount) AS cogs FROM fact_sales_item GROUP BY year)
        SELECT di.year,
               ROUND(di.avg_daily_inv, 2)                                    AS avg_daily_inv,
               ROUND(cg.cogs, 2)                                             AS period_cogs,
               ROUND(((cg.cogs / di.d) * 365.0) / NULLIF(di.avg_daily_inv, 0), 2) AS turnover_x,
               ROUND(di.avg_daily_inv / NULLIF(cg.cogs / di.d, 0), 1)       AS dsi_days
        FROM di JOIN cg ON di.year = cg.year ORDER BY di.year
    """)

    # KPI-15: Fill Rate
    results["KPI-15"] = _fetch(conn, """
        WITH combined AS (
            SELECT year, SUM(quantity_kg) AS ful, 0.0 AS unmet FROM fact_sales_item GROUP BY year
            UNION ALL
            SELECT year, SUM(fulfilled_qty_kg), SUM(unmet_qty_kg) FROM fact_unmet_demand GROUP BY year
        )
        SELECT year,
               ROUND(SUM(ful),2) AS fulfilled_kg,
               ROUND(SUM(unmet),2) AS unmet_kg,
               ROUND(SUM(ful)/NULLIF(SUM(ful)+SUM(unmet),0)*100,2) AS fill_rate_pct
        FROM combined GROUP BY year ORDER BY year
    """)

    # KPI-16: Stock Ageing latest month-end
    results["KPI-16"] = _fetch(conn, """
        WITH latest AS (SELECT MAX(month_end_date) AS me FROM fact_stock_age_monthly)
        SELECT sku_code, grade_band,
               ROUND(SUM(remaining_qty_kg),2) AS total_kg,
               ROUND(SUM(CASE WHEN is_aged_over_60d=1 THEN remaining_qty_kg ELSE 0 END),2) AS aged_60d_kg,
               ROUND(SUM(CASE WHEN is_aged_over_60d=1 THEN remaining_qty_kg ELSE 0 END)/
                     NULLIF(SUM(remaining_qty_kg),0)*100,2) AS aged_pct
        FROM fact_stock_age_monthly f JOIN latest l ON f.month_end_date=l.me
        GROUP BY sku_code, grade_band ORDER BY aged_pct DESC
    """)

    # KPI-17: DSO at 2024-12-31 and 2025-12-31
    results["KPI-17"] = _fetch(conn, """
        WITH ar AS (
            SELECT '2024-12-31' AS dt, SUM(open_balance) AS open_ar
            FROM fact_ar_aging_monthly WHERE month_end_date='2024-12-31'
            UNION ALL
            SELECT '2025-12-31', SUM(open_balance)
            FROM fact_ar_aging_monthly WHERE month_end_date='2025-12-31'
        ),
        inv AS (
            SELECT '2024-12-31' AS dt, SUM(total_invoice_amount) AS invoiced
            FROM sales_invoices WHERE invoice_date BETWEEN '2024-01-01' AND '2024-12-31'
            UNION ALL
            SELECT '2025-12-31', SUM(total_invoice_amount)
            FROM sales_invoices WHERE invoice_date BETWEEN '2025-01-01' AND '2025-12-31'
        )
        SELECT a.dt, ROUND(a.open_ar,2), ROUND(i.invoiced,2),
               ROUND(a.open_ar/NULLIF(i.invoiced/365.0,0),1) AS dso_days
        FROM ar a JOIN inv i ON a.dt=i.dt ORDER BY a.dt
    """)

    # KPI-18: Overdue ratio at latest month-end
    results["KPI-18"] = _fetch(conn, """
        WITH latest AS (SELECT MAX(month_end_date) AS me FROM fact_ar_aging_monthly)
        SELECT month_end_date,
               ROUND(SUM(open_balance),2)                                      AS total_open_ar,
               ROUND(SUM(CASE WHEN is_overdue=1 THEN open_balance ELSE 0 END),2) AS overdue_ar,
               ROUND(SUM(CASE WHEN is_overdue=1 THEN open_balance ELSE 0 END)/
                     NULLIF(SUM(open_balance),0)*100,2)                         AS overdue_pct,
               COUNT(DISTINCT CASE WHEN is_overdue=1 THEN invoice_id END)      AS overdue_invoices
        FROM fact_ar_aging_monthly f JOIN latest l ON f.month_end_date=l.me
        GROUP BY month_end_date
    """)

    # KPI-19: CEI
    results["KPI-19"] = _fetch(conn, """
        WITH period_ar AS (
            SELECT year,
                   SUM(CASE WHEN month_number=1  THEN open_balance ELSE 0 END) AS jan_ar,
                   SUM(CASE WHEN month_number=12 THEN open_balance ELSE 0 END) AS dec_ar,
                   SUM(CASE WHEN month_number=12 AND is_overdue=0 THEN open_balance ELSE 0 END) AS dec_ar_not_due
            FROM fact_ar_aging_monthly GROUP BY year
        ),
        ai AS (
            SELECT dd.year, SUM(si.total_invoice_amount) AS credit_sales
            FROM sales_invoices si JOIN dim_date dd ON si.invoice_date=dd.calendar_date GROUP BY dd.year
        )
        SELECT pa.year,
               ROUND(pa.jan_ar,2) AS opening_ar,
               ROUND(ai.credit_sales,2) AS credit_sales,
               ROUND(pa.dec_ar,2) AS ending_ar,
               ROUND((pa.jan_ar+ai.credit_sales-pa.dec_ar)/
                     NULLIF(pa.jan_ar+ai.credit_sales-pa.dec_ar_not_due,0)*100,2) AS cei_pct
        FROM period_ar pa JOIN ai ON pa.year=ai.year ORDER BY pa.year
    """)

    log.info("All 19 KPI query groups executed successfully.")
    return results


# ---------------------------------------------------------------------------
# Step 3 — Generate KPI Report
# ---------------------------------------------------------------------------
def _fmt_inr(val: float | None) -> str:
    if val is None:
        return "N/A"
    return f"₹ {val:>18,.2f}"


def _fmt_pct(val: float | None) -> str:
    if val is None:
        return "N/A"
    return f"{val:>8.2f} %"


def step3_write_report(results: dict) -> None:
    log.info("=" * 60)
    log.info("STEP 3 — Writing KPI report …")
    log.info("=" * 60)

    lines: list[str] = []
    a = lines.append

    a("# Phase 2 KPI Report — Konkan Kernel Traders")
    a("")
    a("> [!NOTE]")
    a("> **SYNTHETIC DATA DISCLAIMER:** All business records, customers, suppliers,")
    a("> transactions and financial results in this report are entirely synthetic and")
    a("> generated deterministically (SEED=42) for portfolio demonstration purposes only.")
    a("> No real company, person, price or market data is represented.")
    a("")
    a("---")
    a("")

    # ------- KPI-01 Revenue -------
    a("## KPI-01: Net Sales Revenue (ex-GST)")
    a("")
    a("| Year | Invoices | Net Revenue (₹) | Gross Sales (₹) | Discounts (₹) |")
    a("| ---: | -------: | --------------: | --------------: | ------------: |")
    for row in results["KPI-01"]:
        a(f"| {row[0]} | {row[1]:,} | {row[2]:,.2f} | {row[3]:,.2f} | {row[4]:,.2f} |")
    a("")

    # ------- KPI-02 Volume -------
    a("## KPI-02: Total Volume Sold")
    a("")
    a("| Year | Total kg | Total MT |")
    a("| ---: | -------: | -------: |")
    for row in results["KPI-02"]:
        a(f"| {row[0]} | {row[1]:,.2f} | {row[2]:,.3f} |")
    a("")

    # ------- KPI-05 YoY -------
    a("## KPI-05: Year-over-Year Revenue Growth")
    a("")
    a("| Year | Net Revenue (₹) | Prior Year (₹) | YoY Growth |")
    a("| ---: | --------------: | -------------: | ---------: |")
    for row in results["KPI-05"]:
        yoy = f"{row[3]:+.2f} %" if row[3] is not None else "—"
        a(f"| {row[0]} | {row[1]:,.2f} | {row[2] or '—':>14} | {yoy} |")
    a("")

    # ------- KPI P&L -------
    a("## KPI-06 / 07 / 08: P&L Summary (COGS, Gross Profit, Margin)")
    a("")
    a("| Year | Net Revenue (₹) | COGS (₹) | Gross Profit (₹) | COGS % | GM % |")
    a("| ---: | --------------: | -------: | ---------------: | -----: | ---: |")
    for row in results["KPI-PNL"]:
        a(f"| {row[0]} | {row[1]:,.2f} | {row[2]:,.2f} | {row[3]:,.2f} | {row[4]:.2f}% | **{row[5]:.2f}%** |")
    a("")

    # ------- KPI-09 GP/kg -------
    a("## KPI-09: Gross Profit per kg by SKU")
    a("")
    a("| SKU | Product | Grade Band | Vol (kg) | GP/kg (₹) | GM % |")
    a("| --- | ------- | ---------- | -------: | --------: | ---: |")
    for row in results["KPI-09"]:
        a(f"| {row[0]} | {row[1]} | {row[2]} | {row[3]:,.2f} | {row[4]:,.2f} | {row[5]:.2f}% |")
    a("")

    # ------- KPI Procurement -------
    a("## KPI-10 / 11: Procurement Spend & Logistics Burden")
    a("")
    a("| Year | Qty (kg) | Base Spend (₹) | Logistics (₹) | Landed Spend (₹) | Logistics Burden |")
    a("| ---: | -------: | -------------: | ------------: | ---------------: | ---------------: |")
    for row in results["KPI-PROC"]:
        a(f"| {row[0]} | {row[1]:,.2f} | {row[2]:,.2f} | {row[3]:,.2f} | {row[4]:,.2f} | {row[5]:.4f}% |")
    a("")

    # ------- KPI-13 / 14 Turnover -------
    a("## KPI-13 / 14: Inventory Turnover & Days Sales of Inventory (DSI)")
    a("")
    a("| Year | Avg Daily Inv (₹) | Period COGS (₹) | Turnover (×) | DSI (days) |")
    a("| ---: | ----------------: | --------------: | -----------: | ---------: |")
    for row in results["KPI-TURNOVER"]:
        a(f"| {row[0]} | {row[1]:,.2f} | {row[2]:,.2f} | {row[3]:.2f}× | {row[4]:.1f} |")
    a("")

    # ------- KPI-15 Fill Rate -------
    a("## KPI-15: Order Fill Rate")
    a("")
    a("| Year | Fulfilled (kg) | Unmet (kg) | Fill Rate % |")
    a("| ---: | -------------: | ---------: | ----------: |")
    for row in results["KPI-15"]:
        a(f"| {row[0]} | {row[1]:,.2f} | {row[2]:,.2f} | {row[3]:.2f}% |")
    a("")

    # ------- KPI-16 Stock Ageing -------
    a("## KPI-16: Stock Ageing Index (> 60 Days)")
    a("")
    a("| SKU | Grade Band | Total kg | Aged >60d kg | Aged % |")
    a("| --- | ---------- | -------: | -----------: | -----: |")
    for row in results["KPI-16"]:
        a(f"| {row[0]} | {row[1]} | {row[2]:,.2f} | {row[3]:,.2f} | {row[4]:.2f}% |")
    a("")

    # ------- KPI-17 DSO -------
    a("## KPI-17: Days Sales Outstanding (DSO)")
    a("")
    a("| As-Of Date | Open AR (₹) | Annual Invoiced (₹) | DSO (days) |")
    a("| ---------- | ----------: | ------------------: | ---------: |")
    for row in results["KPI-17"]:
        a(f"| {row[0]} | {row[1]:,.2f} | {row[2]:,.2f} | **{row[3]}** |")
    a("")

    # ------- KPI-18 Overdue -------
    a("## KPI-18: AR Overdue Ratio %")
    a("")
    for row in results["KPI-18"]:
        a(f"**As of {row[0]}:**  "
          f"Total Open AR = ₹ {row[1]:,.2f} | "
          f"Overdue AR = ₹ {row[2]:,.2f} | "
          f"Overdue % = **{row[3]:.2f}%** | "
          f"Overdue Invoices = {row[4]}")
    a("")

    # ------- KPI-19 CEI -------
    a("## KPI-19: Collection Efficiency Index (CEI)")
    a("")
    a("| Year | Opening AR (₹) | Credit Sales (₹) | Ending AR (₹) | CEI % |")
    a("| ---: | -------------: | ---------------: | ------------: | -----: |")
    for row in results["KPI-19"]:
        a(f"| {row[0]} | {row[1]:,.2f} | {row[2]:,.2f} | {row[3]:,.2f} | **{row[4]:.2f}%** |")
    a("")

    # ------- Benchmark Summary -------
    a("---")
    a("")
    a("## Benchmark Validation Matrix")
    a("")
    a("| KPI | Metric | Synthetic Result | Target Range | Status |")
    a("| --- | ------ | :--------------: | :----------: | :----: |")

    # Extract values for benchmark table
    pnl_rows = {r[0]: r for r in results["KPI-PNL"]}
    rev_2025 = pnl_rows.get(2025, [None]*6)[1]
    gm_2025  = pnl_rows.get(2025, [None]*6)[5]
    turn_rows = {r[0]: r for r in results["KPI-TURNOVER"]}
    turn_2025 = turn_rows.get(2025, [None]*5)[3]
    dsi_2025  = turn_rows.get(2025, [None]*5)[4]
    fill_rows = {r[0]: r for r in results["KPI-15"]}
    fill_2025 = fill_rows.get(2025, [None]*4)[3]
    proc_rows = {r[0]: r for r in results["KPI-PROC"]}
    log_bur   = proc_rows.get(2025, [None]*6)[5]
    dso_row   = results["KPI-17"][-1] if results["KPI-17"] else [None]*4
    dso_days  = dso_row[3] if dso_row else None
    overdue_row = results["KPI-18"][0] if results["KPI-18"] else [None]*5
    overdue_pct = overdue_row[3] if overdue_row else None
    cei_rows  = {r[0]: r for r in results["KPI-19"]}
    cei_2025  = cei_rows.get(2025, [None]*5)[4]

    def status(val, low, high, invert=False):
        if val is None:
            return "⚪ N/A"
        ok = low <= val <= high
        if invert:
            ok = val <= high
        return "✅ Pass" if ok else "⚠️ Review"

    a(f"| KPI-08 | Blended Gross Margin % | {gm_2025:.2f}% | 12.50% – 14.50% | {status(gm_2025, 12.5, 14.5)} |")
    a(f"| KPI-11 | Logistics Burden % | {log_bur:.4f}% | 1.80% – 2.50% | {status(log_bur, 1.8, 2.5)} |")
    a(f"| KPI-13 | Inv Turnover (2025) | {turn_2025:.2f}× | 6.5× – 8.5× | {status(turn_2025, 6.5, 8.5)} |")
    a(f"| KPI-14 | DSI (2025) | {dsi_2025:.1f} days | 42 – 55 days | {status(dsi_2025, 42, 55)} |")
    a(f"| KPI-15 | Order Fill Rate (2025) | {fill_2025:.2f}% | ≥ 97.5% | {'⚠️ Below target (intentional festive stockout)' if fill_2025 < 97.5 else '✅ Pass'} |")
    if dso_days:
        a(f"| KPI-17 | DSO (2025-12-31) | {dso_days} days | 28 – 35 days | {status(dso_days, 28, 35)} |")
    if overdue_pct:
        a(f"| KPI-18 | Overdue AR % | {overdue_pct:.2f}% | < 15.0% | {status(overdue_pct, 0, 15, invert=True)} |")
    if cei_2025:
        a(f"| KPI-19 | CEI % (2025) | {cei_2025:.2f}% | 85.0% – 92.0% | {status(cei_2025, 85.0, 92.0)} |")
    a("")
    a("---")
    a("")
    a("*Report generated by `run_phase2.py` | Cashew Trade Intelligence Portfolio Project*")
    a("")
    a("> **SYNTHETIC DATA:** All figures above are generated from deterministic synthetic data")
    a("> using SEED=42. No real financial, supplier, or customer data was used.")

    report_text = "\n".join(lines)
    REPORT_PATH.write_text(report_text, encoding="utf-8")
    log.info("KPI report written to: %s", REPORT_PATH)


# ---------------------------------------------------------------------------
# Main Orchestrator
# ---------------------------------------------------------------------------
def main() -> None:
    log.info("=" * 60)
    log.info("  CASHEW TRADE INTELLIGENCE — PHASE 2")
    log.info("  SQL Transformations & Analytical Views")
    log.info("=" * 60)

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. Run python run_phase1.py first."
        )

    t0 = time.perf_counter()

    # Step 1: Build all views
    step1_build_views()

    # Step 2: Run all KPI queries
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        results = step2_run_kpi_queries(conn)
        step3_write_report(results)
    finally:
        conn.close()

    elapsed = time.perf_counter() - t0
    log.info("")
    log.info("=" * 60)
    log.info("  PHASE 2 COMPLETE — %.2f seconds", elapsed)
    log.info("  SQL views: 10 analytical views in SQLite")
    log.info("  SQL files: sql/01_dimensions.sql")
    log.info("             sql/02_fact_views.sql")
    log.info("             sql/03_ar_views.sql")
    log.info("             sql/04_kpi_queries.sql (reference)")
    log.info("  KPI report: reports/phase2_kpi_report.md")
    log.info("=" * 60)


if __name__ == "__main__":
    main()
