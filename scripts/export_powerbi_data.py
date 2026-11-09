"""
export_powerbi_data.py
======================
Cashew Trade Intelligence — Konkan Kernel Traders
Power BI Star-Schema Export Engine with Precision Preservation.

Exports analytical views from data/database/cashew_trade.db to data/powerbi_export/*.csv.
Guarantees explicit decimal precision formatting (e.g. %.2f for quantity_kg and currency)
to prevent Power Query from erroneously inferring Int64.Type (Whole Number) based on the
first 1,000 rows.

Usage:
    python scripts/export_powerbi_data.py --table fact_sales_item
    python scripts/export_powerbi_data.py --all
"""

from __future__ import annotations

import argparse
import logging
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "database" / "cashew_trade.db"
EXPORT_DIR = PROJECT_ROOT / "data" / "powerbi_export"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

ALL_TABLES = [
    "dim_date",
    "dim_product",
    "dim_customer",
    "dim_supplier",
    "fact_sales_item",
    "fact_purchase_item",
    "fact_inventory_daily",
    "fact_unmet_demand",
    "fact_ar_aging_monthly",
    "fact_stock_age_monthly",
]


def export_fact_sales_item(conn: sqlite3.Connection) -> None:
    """
    Export fact_sales_item with strict decimal formatting on quantity_kg.

    The first 1,164 rows of fact_sales_item happen to be integer quantities.
    If exported with default float serialization, values appear as '100.0' or '100',
    causing Power Query's 1,000-row sample detector to infer Int64.Type (Whole Number).
    Coercing to Int64 rounds the 12 partial-fill decimal rows, causing a +0.52 kg error
    (915,695.00 kg vs certified 915,694.48 kg).

    Formatting explicitly as '%.2f' ensures all values have visible two-decimal precision.
    """
    log.info("Exporting fact_sales_item from SQLite...")
    df = pd.read_sql_query("SELECT * FROM fact_sales_item", conn)

    # Validate source sum before export
    source_sum = df["quantity_kg"].sum()
    log.info("Source SQLite quantity_kg sum: %.2f kg", source_sum)
    assert np.isclose(source_sum, 915694.48), f"Source sum mismatch: {source_sum}"

    # Format quantity_kg explicitly to 2 decimal places (e.g. 100.00, 161.83)
    df["quantity_kg"] = df["quantity_kg"].round(2).apply(lambda x: f"{x:.2f}")

    # Format 2-decimal monetary fields
    monetary_cols = [
        "gross_amount", "discount_amount", "net_taxable_amount",
        "total_cogs_amount", "line_gross_profit", "gst_amount",
        "total_invoice_amount", "current_paid_amount", "current_balance_amount"
    ]
    for col in monetary_cols:
        if col in df.columns:
            df[col] = df[col].round(2).apply(lambda x: f"{x:.2f}")

    # Format 4-decimal rate fields
    rate_cols = ["realized_asp_per_kg", "realized_cogs_per_kg", "gross_profit_per_kg", "line_gross_margin_ratio"]
    for col in rate_cols:
        if col in df.columns:
            df[col] = df[col].round(4).apply(lambda x: f"{x:.4f}")

    out_file = EXPORT_DIR / "fact_sales_item.csv"
    df.to_csv(out_file, index=False)
    log.info("Written %d rows to %s", len(df), out_file)

    # Post-export verification
    df_read = pd.read_csv(out_file)
    read_sum = df_read["quantity_kg"].sum()
    read_mt = read_sum / 1000.0
    non_ints = (df_read["quantity_kg"] != df_read["quantity_kg"].astype(int)).sum()

    log.info("Post-Export Verification:")
    log.info("  Total Sales Volume (kg) : %.2f kg (Target: 915,694.48 kg)", read_sum)
    log.info("  Total Sales Volume (MT) : %.5f MT (Target: 915.69448 MT)", read_mt)
    log.info("  Non-integer rows        : %d rows (Target: 12 rows)", non_ints)

    assert np.isclose(read_sum, 915694.48), f"Readback sum mismatch: {read_sum}"
    assert np.isclose(read_mt, 915.69448), f"Readback MT mismatch: {read_mt}"
    assert non_ints == 12, f"Expected 12 non-integer rows, found {non_ints}"
    log.info("SUCCESS: fact_sales_item.csv exported and verified with zero precision loss.")


def export_generic_table(conn: sqlite3.Connection, table_name: str) -> None:
    """Export a table or view directly to CSV."""
    log.info("Exporting %s from SQLite...", table_name)
    df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
    out_file = EXPORT_DIR / f"{table_name}.csv"
    df.to_csv(out_file, index=False)
    log.info("Written %d rows to %s", len(df), out_file)


def main() -> None:
    parser = argparse.ArgumentParser(description="Export star schema tables for Power BI")
    parser.add_argument("--table", choices=ALL_TABLES + ["all"], default="fact_sales_item",
                        help="Table to export (default: fact_sales_item)")
    args = parser.parse_args()

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)

    if args.table == "fact_sales_item":
        export_fact_sales_item(conn)
    elif args.table == "all":
        for t in ALL_TABLES:
            if t == "fact_sales_item":
                export_fact_sales_item(conn)
            else:
                export_generic_table(conn, t)
    else:
        export_generic_table(conn, args.table)

    conn.close()


if __name__ == "__main__":
    main()

