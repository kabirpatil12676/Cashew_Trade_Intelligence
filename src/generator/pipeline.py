"""
Generator Pipeline Orchestrator for Konkan Kernel Traders
Executes full deterministic generation and outputs all raw datasets to data/raw/.
"""

import os
import logging
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any

from src.config.parameters import RANDOM_SEED
from src.generator.entities import (
    generate_geography,
    generate_products,
    generate_suppliers,
    generate_customers,
    generate_date_dimension,
)
from src.generator.simulation import run_simulation
from src.generator.payments import generate_payments_and_allocations

logger = logging.getLogger("CashewTrade.Generator")


def run_generation_pipeline(raw_dir: Path, seed: int = RANDOM_SEED) -> Dict[str, pd.DataFrame]:
    """
    Generate all synthetic datasets deterministically and save raw CSVs.
    """
    logger.info(f"Starting synthetic generation pipeline with SEED = {seed}...")
    rng = np.random.default_rng(seed)

    raw_dir.mkdir(parents=True, exist_ok=True)

    # 1. Generate Master Entities
    logger.info("Generating Master Entities (Geography, Products, Suppliers, Customers, Date Dimension)...")
    geography_df = generate_geography()
    products_df = generate_products()
    suppliers_df = generate_suppliers(rng)
    customers_df = generate_customers(rng, target_count=85)
    dim_date_df = generate_date_dimension()

    # 2. Run Chronological Simulation
    logger.info("Running Chronological State Machine Simulation (2023-2025)...")
    (
        purchase_receipts_df,
        purchase_receipt_items_df,
        sales_invoices_df,
        sales_invoice_items_df,
        inventory_ledger_df,
        inventory_layers_df,
        unfulfilled_orders_df,
        fact_inventory_daily_df,
    ) = run_simulation(customers_df, suppliers_df, geography_df, rng)

    # 3. Generate Payments and FIFO Allocations
    logger.info("Generating Customer Payments and FIFO Settlement Allocations...")
    (
        customer_payments_df,
        payment_allocations_df,
        updated_sales_invoices_df,
    ) = generate_payments_and_allocations(sales_invoices_df, customers_df, rng)

    datasets = {
        "geography": geography_df,
        "products": products_df,
        "suppliers": suppliers_df,
        "customers": customers_df,
        "dim_date": dim_date_df,
        "purchase_receipts": purchase_receipts_df,
        "purchase_receipt_items": purchase_receipt_items_df,
        "sales_invoices": updated_sales_invoices_df,
        "sales_invoice_items": sales_invoice_items_df,
        "inventory_ledger": inventory_ledger_df,
        "inventory_layers": inventory_layers_df,
        "unfulfilled_orders": unfulfilled_orders_df,
        "customer_payments": customer_payments_df,
        "payment_allocations": payment_allocations_df,
        "fact_inventory_daily": fact_inventory_daily_df,
    }

    # Save to data/raw/
    logger.info(f"Writing {len(datasets)} raw CSV files to {raw_dir}...")
    for name, df in datasets.items():
        csv_path = raw_dir / f"{name}.csv"
        df.to_csv(csv_path, index=False)
        logger.info(f"  -> Saved {name}.csv ({len(df):,} records)")

    logger.info("Synthetic data generation pipeline completed successfully.")
    return datasets

