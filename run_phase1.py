"""
Master Orchestration Script for Phase 1 - Project Foundation & Synthetic Data Engine
Executes Generator -> Data Cleaner -> SQLite Relational DB Loader -> Profiler -> Automated Tests.
"""

import sys
import os
import logging
import pytest
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("CashewTrade.Orchestrator")

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "clean"
DB_PATH = BASE_DIR / "data" / "database" / "cashew_trade.db"
SCHEMA_PATH = BASE_DIR / "src" / "database" / "schema.sql"
REPORT_PATH = BASE_DIR / "reports" / "data_profiling_report.md"


def main():
    logger.info("================================================================================")
    logger.info("  CASHEW TRADE INTELLIGENCE — PHASE 1 FOUNDATION & SYNTHETIC DATA ENGINE")
    logger.info("  Commercial Simulation & Accounting Reconciliation for Konkan Kernel Traders")
    logger.info("================================================================================")

    # 1. Run Generation Pipeline
    logger.info("\n--- STEP 1: SYNTHETIC DATA GENERATION ENGINE ---")
    from src.generator.pipeline import run_generation_pipeline
    raw_datasets = run_generation_pipeline(RAW_DIR)

    # 2. Run Cleaning Pipeline
    logger.info("\n--- STEP 2: DATA CLEANING & STANDARDIZATION ENGINE ---")
    from src.cleaning.cleaner import run_cleaning_pipeline
    clean_datasets = run_cleaning_pipeline(RAW_DIR, CLEAN_DIR)

    # 3. Load SQLite Relational Database
    logger.info("\n--- STEP 3: SQLITE RELATIONAL DATABASE LOADER ---")
    from src.database.loader import load_database
    record_counts = load_database(CLEAN_DIR, DB_PATH, SCHEMA_PATH)

    # 4. Generate Profiling Report
    logger.info("\n--- STEP 4: AUTOMATED DATA PROFILING & REPORTING ---")
    from src.profiling.profiler import generate_profiling_report
    generate_profiling_report(CLEAN_DIR, REPORT_PATH)

    # 5. Run Automated Verification Tests
    logger.info("\n--- STEP 5: RUNNING AUTOMATED AUDIT & RECONCILIATION TESTS ---")
    test_file = str(BASE_DIR / "tests" / "test_validation.py")
    retcode = pytest.main(["-v", test_file])

    if retcode == 0:
        logger.info("\n================================================================================")
        logger.info("  ALL PHASE 1 RECONCILIATION AND VALIDATION TESTS PASSED (100% SUCCESS)!")
        logger.info("================================================================================")
    else:
        logger.error(f"\nPhase 1 validation tests failed with exit code {retcode}!")
        sys.exit(retcode)


if __name__ == "__main__":
    main()

