"""
build_views.py
==============
Phase 2 — SQL View Builder for Cashew Trade Intelligence.

Reads every SQL file from the sql/ directory (01 through 03) and executes
each statement against the SQLite database to create or replace all analytical
views. The KPI query file (04_kpi_queries.sql) is not executed here — it is
intended as an interactive reference script.

Usage:
    python src/database/build_views.py

The script is idempotent: all view DDL uses DROP VIEW IF EXISTS before
CREATE VIEW, so it can be re-run safely at any time.

DISCLAIMER: All data is SYNTHETIC and generated for portfolio demonstration.
"""

from __future__ import annotations

import logging
import re
import sqlite3
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH      = PROJECT_ROOT / "data" / "database" / "cashew_trade.db"
SQL_DIR      = PROJECT_ROOT / "sql"

# SQL files to execute in order (04 is a query reference, not DDL)
SQL_DDL_FILES = [
    "01_dimensions.sql",
    "02_fact_views.sql",
    "03_ar_views.sql",
]

# Expected views to verify after creation
EXPECTED_VIEWS = [
    "dim_product",
    "dim_customer",
    "dim_supplier",
    "fact_sales_item",
    "fact_purchase_item",
    "fact_unmet_demand",
    "fact_stock_age_monthly",
    "fact_ar_aging_monthly",
    "v_monthly_sales_trend",
    "v_as_of_ar_detail",
]

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def split_sql_statements(sql_text: str) -> list[str]:
    """
    Split a SQL file into individual executable statements.

    SQLite's executescript() cannot be used here because it implicitly commits,
    which interferes with FK-pragma state. We split on semicolons while
    ignoring semicolons inside single-line comments.
    """
    # Remove single-line comments before splitting
    cleaned = re.sub(r"--[^\n]*", "", sql_text)
    # Split on semicolons
    stmts = [s.strip() for s in cleaned.split(";")]
    # Filter blanks
    return [s for s in stmts if s]


def execute_sql_file(conn: sqlite3.Connection, sql_file: Path) -> int:
    """Execute all statements from a SQL file. Returns count of statements run."""
    log.info("Loading: %s", sql_file.name)
    sql_text = sql_file.read_text(encoding="utf-8")
    statements = split_sql_statements(sql_text)
    executed = 0
    for stmt in statements:
        try:
            conn.execute(stmt)
            executed += 1
        except sqlite3.Error as exc:
            log.error("SQL error in %s:\n  %s\n  Statement (first 120 chars): %s",
                      sql_file.name, exc, stmt[:120])
            raise
    conn.commit()
    log.info("  → %d statement(s) executed successfully.", executed)
    return executed


def verify_views(conn: sqlite3.Connection) -> bool:
    """Check that all expected views exist in the database."""
    cur = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'view' ORDER BY name"
    )
    existing = {row[0] for row in cur.fetchall()}
    missing  = [v for v in EXPECTED_VIEWS if v not in existing]
    if missing:
        log.error("Missing views after build: %s", missing)
        return False
    log.info("View verification PASSED — %d views present.", len(existing))
    return True


def spot_check_views(conn: sqlite3.Connection) -> None:
    """
    Run a quick row-count spot-check on each analytical view to confirm
    they return data (non-zero rows) and that joins are correct.
    """
    checks = {
        "dim_product":           "SELECT COUNT(*) FROM dim_product",
        "dim_customer":          "SELECT COUNT(*) FROM dim_customer",
        "dim_supplier":          "SELECT COUNT(*) FROM dim_supplier",
        "fact_sales_item":       "SELECT COUNT(*) FROM fact_sales_item",
        "fact_purchase_item":    "SELECT COUNT(*) FROM fact_purchase_item",
        "fact_unmet_demand":     "SELECT COUNT(*) FROM fact_unmet_demand",
        "fact_stock_age_monthly":"SELECT COUNT(*) FROM fact_stock_age_monthly",
        "fact_ar_aging_monthly": "SELECT COUNT(*) FROM fact_ar_aging_monthly",
        "v_monthly_sales_trend": "SELECT COUNT(*) FROM v_monthly_sales_trend",
        "v_as_of_ar_detail":     "SELECT COUNT(*) FROM v_as_of_ar_detail",
    }
    log.info("Spot-checking view row counts …")
    all_ok = True
    for view, query in checks.items():
        try:
            row_count = conn.execute(query).fetchone()[0]
            status = "OK" if row_count > 0 else "EMPTY ⚠"
            if row_count == 0:
                all_ok = False
            log.info("  %-30s  %8d rows  [%s]", view, row_count, status)
        except sqlite3.Error as exc:
            log.error("  %-30s  ERROR: %s", view, exc)
            all_ok = False
    if all_ok:
        log.info("All spot-checks PASSED.")
    else:
        log.warning("One or more views returned zero rows — review SQL logic.")


def print_summary(conn: sqlite3.Connection) -> None:
    """Print a quick KPI sanity-check to the console."""
    log.info("")
    log.info("=" * 70)
    log.info("  PHASE 2 QUICK KPI SANITY CHECK")
    log.info("=" * 70)

    # Revenue & Margin
    row = conn.execute("""
        SELECT
            ROUND(SUM(net_taxable_amount), 2)                              AS net_revenue,
            ROUND(SUM(total_cogs_amount), 2)                               AS cogs,
            ROUND(SUM(net_taxable_amount - total_cogs_amount) /
                  NULLIF(SUM(net_taxable_amount), 0) * 100, 2)             AS gm_pct,
            ROUND(SUM(quantity_kg) / 1000.0, 2)                            AS vol_mt,
            COUNT(DISTINCT invoice_id)                                     AS invoices
        FROM fact_sales_item
    """).fetchone()
    log.info("  Net Revenue (3yr):   ₹ {:>18,.2f}".format(row[0]))
    log.info("  Sales COGS (3yr):    ₹ {:>18,.2f}".format(row[1]))
    log.info("  Blended GM %%:        {:>18.2f} %%".format(row[2]))
    log.info("  Volume Sold (3yr):   {:>18.2f} MT".format(row[3]))
    log.info("  Sales Invoices:      {:>18,d}".format(row[4]))

    # Procurement
    row = conn.execute("""
        SELECT
            ROUND(SUM(landed_cost_amount), 2)                              AS landed_spend,
            ROUND(SUM(allocated_freight + allocated_handling) /
                  NULLIF(SUM(base_amount), 0) * 100, 4)                    AS logistics_burden_pct
        FROM fact_purchase_item
    """).fetchone()
    log.info("  Landed Procurement:  ₹ {:>18,.2f}".format(row[0]))
    log.info("  Logistics Burden:    {:>18.4f} %%".format(row[1]))

    # AR
    row = conn.execute("""
        SELECT ROUND(SUM(open_balance), 2) AS open_ar
        FROM fact_ar_aging_monthly
        WHERE month_end_date = '2025-12-31'
    """).fetchone()
    if row and row[0]:
        log.info("  Open AR @ 2025-12-31:₹ {:>18,.2f}".format(row[0]))

    # Stock age
    row = conn.execute("""
        WITH latest AS (SELECT MAX(month_end_date) AS me FROM fact_stock_age_monthly)
        SELECT
            ROUND(SUM(remaining_qty_kg), 2)                                AS total_kg,
            ROUND(SUM(CASE WHEN is_aged_over_60d = 1 THEN remaining_qty_kg ELSE 0 END), 2) AS aged_kg,
            ROUND(SUM(CASE WHEN is_aged_over_60d = 1 THEN remaining_qty_kg ELSE 0 END) /
                  NULLIF(SUM(remaining_qty_kg), 0) * 100, 2)               AS aged_pct
        FROM fact_stock_age_monthly f JOIN latest l ON f.month_end_date = l.me
    """).fetchone()
    if row and row[0]:
        log.info("  Aged Stock > 60d:    {:>18.2f} %%  ({:,.0f} kg)".format(row[2], row[1]))

    log.info("=" * 70)
    log.info("  Phase 2 build COMPLETE.")
    log.info("=" * 70)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    log.info("Phase 2 — SQL View Builder starting …")
    log.info("Database: %s", DB_PATH)

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. Run run_phase1.py first."
        )

    t0 = time.perf_counter()

    conn = sqlite3.connect(str(DB_PATH))
    # Enable FK constraints for this session
    conn.execute("PRAGMA foreign_keys = ON;")
    # Use WAL mode for better concurrent read performance
    conn.execute("PRAGMA journal_mode = WAL;")

    try:
        total_statements = 0
        for filename in SQL_DDL_FILES:
            sql_path = SQL_DIR / filename
            if not sql_path.exists():
                raise FileNotFoundError(f"SQL file not found: {sql_path}")
            total_statements += execute_sql_file(conn, sql_path)

        ok = verify_views(conn)
        if not ok:
            raise RuntimeError("View verification failed — check SQL logs above.")

        spot_check_views(conn)
        print_summary(conn)

    finally:
        conn.close()

    elapsed = time.perf_counter() - t0
    log.info("Total SQL statements executed: %d", total_statements)
    log.info("Completed in %.2f seconds.", elapsed)


if __name__ == "__main__":
    main()

