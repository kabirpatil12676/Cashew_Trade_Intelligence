"""
SQLite Relational Database Loader for Konkan Kernel Traders
Executes schema DDL, loads cleaned datasets into SQLite, and builds analytical views.
"""

import os
import sqlite3
import logging
import pandas as pd
from pathlib import Path
from typing import Dict, Any

logger = logging.getLogger("CashewTrade.Database")


def load_database(clean_dir: Path, db_path: Path, schema_path: Path) -> Dict[str, int]:
    """
    Initialize SQLite database, apply schema DDL, and load all cleaned tables in foreign-key order.
    """
    logger.info(f"Connecting to SQLite database at {db_path}...")
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # Remove existing DB if present to start completely clean
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA foreign_keys = ON;")

    # Apply Schema DDL
    logger.info(f"Applying schema DDL from {schema_path}...")
    with open(schema_path, "r", encoding="utf-8") as f:
        ddl_script = f.read()
    conn.executescript(ddl_script)

    # Tables in strict dependency order
    table_load_order = [
        "geography",
        "products",
        "suppliers",
        "customers",
        "dim_date",
        "purchase_receipts",
        "purchase_receipt_items",
        "sales_invoices",
        "sales_invoice_items",
        "customer_payments",
        "payment_allocations",
        "inventory_ledger",
        "inventory_layers",
        "unfulfilled_orders",
        "fact_inventory_daily",
    ]

    record_counts: Dict[str, int] = {}

    for tbl in table_load_order:
        csv_file = clean_dir / f"{tbl}.csv"
        if not csv_file.exists():
            raise FileNotFoundError(f"Required clean dataset {csv_file} not found!")

        df = pd.read_csv(csv_file)
        df.to_sql(tbl, conn, if_exists="append", index=False)
        record_counts[tbl] = len(df)
        logger.info(f"  -> Loaded table '{tbl}': {len(df):,} rows")

    # Create Core Analytical Views
    logger.info("Creating Analytical Views...")
    views_sql = """
    -- 1. Customer Receivables Summary View
    CREATE VIEW IF NOT EXISTS v_customer_receivables_summary AS
    SELECT 
        c.customer_id,
        c.customer_name,
        c.customer_channel,
        c.customer_tier,
        c.city,
        c.state,
        c.credit_limit_inr,
        c.credit_terms_days,
        COUNT(DISTINCT s.invoice_id) AS total_invoices_issued,
        COALESCE(SUM(s.total_invoice_amount), 0.0) AS total_invoiced_inr,
        COALESCE(SUM(s.current_paid_amount), 0.0) AS total_paid_inr,
        COALESCE(SUM(s.current_balance_amount), 0.0) AS current_outstanding_ar_inr,
        ROUND((COALESCE(SUM(s.current_balance_amount), 0.0) * 100.0) / NULLIF(c.credit_limit_inr, 0), 2) AS credit_utilization_pct
    FROM customers c
    LEFT JOIN sales_invoices s ON c.customer_id = s.customer_id
    GROUP BY c.customer_id;

    -- 2. SKU Performance Summary View
    CREATE VIEW IF NOT EXISTS v_sku_performance_summary AS
    SELECT 
        p.sku_id,
        p.sku_code,
        p.product_name,
        p.grade_code,
        p.grade_category,
        p.standard_cost_inr,
        p.base_list_price_inr,
        COALESCE(SUM(si.quantity_kg), 0.0) AS total_sold_kg,
        COALESCE(SUM(si.net_taxable_amount), 0.0) AS total_net_revenue_inr,
        COALESCE(SUM(si.total_cogs_amount), 0.0) AS total_cogs_inr,
        COALESCE(SUM(si.line_gross_profit), 0.0) AS total_gross_profit_inr,
        ROUND((COALESCE(SUM(si.line_gross_profit), 0.0) * 100.0) / NULLIF(SUM(si.net_taxable_amount), 0), 2) AS realized_gross_margin_pct,
        ROUND(COALESCE(SUM(si.line_gross_profit), 0.0) / NULLIF(SUM(si.quantity_kg), 0), 2) AS gross_profit_per_kg_inr
    FROM products p
    LEFT JOIN sales_invoice_items si ON p.sku_id = si.sku_id
    GROUP BY p.sku_id;

    -- 3. Monthly Stock Reconciliation View
    CREATE VIEW IF NOT EXISTS v_monthly_reconciliation AS
    WITH monthly_txns AS (
        SELECT 
            strftime('%Y-%m', transaction_timestamp) AS year_month,
            sku_id,
            SUM(CASE WHEN transaction_type = 'INWARD_RECEIPT' THEN quantity_in_kg ELSE 0 END) AS inward_qty,
            SUM(CASE WHEN transaction_type = 'OUTWARD_SALE' THEN quantity_out_kg ELSE 0 END) AS outward_qty,
            SUM(CASE WHEN transaction_type = 'ADJUSTMENT_SHRINKAGE' THEN quantity_out_kg ELSE 0 END) AS shrinkage_qty
        FROM inventory_ledger
        WHERE transaction_type != 'OPENING_BALANCE'
        GROUP BY 1, 2
    )
    SELECT 
        m.year_month,
        m.sku_id,
        p.grade_code,
        m.inward_qty,
        m.outward_qty,
        m.shrinkage_qty,
        (m.inward_qty - m.outward_qty - m.shrinkage_qty) AS net_monthly_change_kg
    FROM monthly_txns m
    JOIN products p ON m.sku_id = p.sku_id;
    """
    conn.executescript(views_sql)
    conn.commit()
    conn.close()

    logger.info("SQLite database loading and view creation completed successfully.")
    return record_counts

