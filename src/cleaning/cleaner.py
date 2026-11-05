"""
Data Cleaning and Standardization Engine for Konkan Kernel Traders
Transforms raw stage datasets into cleaned Gold datasets in data/clean/.
"""

import os
import logging
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any

from src.config.parameters import CITY_ALIAS_MAP

logger = logging.getLogger("CashewTrade.Cleaner")


def clean_customers(raw_df: pd.DataFrame, geo_df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean customer master dataset:
    - Standardize city names using alias mapping
    - Clean whitespace from contact person and names
    - Normalize pincode format
    - Upper-case GSTIN
    - Flag missing phones/emails (impute phone as NOT_PROVIDED, preserve email null)
    - Link city_id from geography master
    """
    df = raw_df.copy()

    # 1. Clean whitespace
    df["contact_person"] = df["contact_person"].astype(str).str.strip()
    df["customer_name"] = df["customer_name"].astype(str).str.strip()
    df["trade_name"] = df["trade_name"].astype(str).str.strip()

    # 2. Normalize city using alias mapping
    def normalize_city(c_val):
        if pd.isna(c_val):
            return "Kolhapur"
        raw_clean = str(c_val).strip()
        return CITY_ALIAS_MAP.get(raw_clean, raw_clean.title())

    df["city"] = df["city"].apply(normalize_city)

    # 3. Clean PIN code (strip internal whitespace)
    df["pincode"] = df["pincode"].astype(str).str.replace(" ", "").str.strip()

    # 4. Clean GSTIN (upper case)
    df["gstin"] = df["gstin"].astype(str).str.strip().str.upper()

    # 5. Handle missing phone and email
    df["phone_missing_flag"] = df["phone_number"].isna()
    df["email_missing_flag"] = df["email"].isna()

    df["phone_number"] = df["phone_number"].fillna("NOT_PROVIDED")
    # Email is left null/None to avoid falsification, but cleanly represented

    # 6. Map city_id from geography
    city_to_id = dict(zip(geo_df["city_name"], geo_df["city_id"]))
    df["city_id"] = df["city"].map(city_to_id).fillna("GEO-001")

    return df


def clean_suppliers(raw_df: pd.DataFrame, geo_df: pd.DataFrame) -> pd.DataFrame:
    """Clean supplier master dataset and map city_id."""
    df = raw_df.copy()
    df["contact_person"] = df["contact_person"].astype(str).str.strip()
    df["supplier_name"] = df["supplier_name"].astype(str).str.strip()
    df["city"] = df["city"].astype(str).str.strip().str.title()
    df["gstin"] = df["gstin"].astype(str).str.strip().str.upper()

    city_to_id = dict(zip(geo_df["city_name"], geo_df["city_id"]))
    df["city_id"] = df["city"].map(city_to_id).fillna("GEO-001")
    return df


def run_cleaning_pipeline(raw_dir: Path, clean_dir: Path) -> Dict[str, pd.DataFrame]:
    """
    Execute full cleaning workflow and save Gold CSV files to data/clean/.
    """
    logger.info(f"Loading raw datasets from {raw_dir}...")
    clean_dir.mkdir(parents=True, exist_ok=True)

    # Load all raw CSVs
    raw_files = list(raw_dir.glob("*.csv"))
    raw_data = {f.stem: pd.read_csv(f) for f in raw_files}

    geo_df = raw_data["geography"]
    customers_clean = clean_customers(raw_data["customers"], geo_df)
    suppliers_clean = clean_suppliers(raw_data["suppliers"], geo_df)

    clean_data = dict(raw_data)
    clean_data["customers"] = customers_clean
    clean_data["suppliers"] = suppliers_clean

    logger.info(f"Writing cleaned datasets to {clean_dir}...")
    for name, df in clean_data.items():
        out_path = clean_dir / f"{name}.csv"
        df.to_csv(out_path, index=False)
        logger.info(f"  -> Cleaned {name}.csv ({len(df):,} records)")

    return clean_data

