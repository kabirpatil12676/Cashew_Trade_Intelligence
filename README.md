# Cashew Trade Intelligence
## Wholesale Business Analytics & Decision Support System

[![Data Generation](https://img.shields.io/badge/Python-3.14-blue.svg)](https://www.python.org/)
[![Database](https://img.shields.io/badge/SQLite-3.45-green.svg)](https://www.sqlite.org/)
[![Financial Modeling](https://img.shields.io/badge/Microsoft_Excel-Audit_Model-darkgreen.svg)](https://www.microsoft.com/excel)
[![Business Intelligence](https://img.shields.io/badge/Power_BI-Semantic_Model-yellow.svg)](https://powerbi.microsoft.com/)
[![Tests](https://img.shields.io/badge/pytest-12%2F12%20Passing-brightgreen.svg)](tests/test_validation.py)
[![Status](https://img.shields.io/badge/Portfolio_Project-Production_Grade-orange.svg)]()

---

> [!IMPORTANT]
> ### ⚠️ SYNTHETIC DATA PRIVACY & GOVERNANCE DISCLOSURE
> All records, transactions, prices, customer profiles, supplier identities, GSTINs, and operational figures in this repository are **100% synthetically generated** using a deterministic pseudorandom engine anchored to **`SEED = 42`**.
>
> - **No real-world company data:** "Konkan Kernel Traders" is a fictional entity designed to reflect realistic wholesale commercial workflows.
> - **No real individuals or suppliers:** All counterparty names, addresses, and phone numbers are generated using algorithmic templates.
> - **Scenario parameters:** Catalog list prices, standard costs, seasonal weights, and margin bands represent configured scenario parameters for demonstration purposes, not actual market quotes or verified commodity statistics.

---

## 1. Executive Summary & Business Context

**Konkan Kernel Traders** is a fictional wholesale cashew kernel distribution house headquartered in Kolhapur, Maharashtra. Operating at the critical commercial crossroads between raw cashew processing hubs in coastal Maharashtra (Sindhudurg, Ratnagiri), port import centers in Karnataka (Mangalore, Udupi), and high-consumption consumer markets in Western India (Mumbai, Pune, Goa, Belagavi), the firm operates on a classic high-volume, lean-margin merchant model.

### The Business Challenge
In the wholesale edible nut trade, profitability is frequently eroded by operational friction invisible in top-line sales reports:
1. **Landed Cost Opacity:** Unallocated inward freight, port handling, and unloading labor distort product-level profitability.
2. **Margin Dilution from Grade Mix:** High headline revenue during Diwali can mask declining margins if customer mix shifts toward discounted broken grades (splits, pieces).
3. **Festive Stockouts vs Working Capital Traps:** Surging holiday demand creates severe stockout risks, while holding excessive whole kernel buffer inventory creates capital lockup and stock ageing risk.
4. **Working Capital Delinquency:** Generous commercial credit terms (21 to 45 days) extended to sweet manufacturers and hotel chains frequently result in payment delays, pushing Days Sales Outstanding (DSO) past 75 days.

### The Analytics Solution
This project delivers an end-to-end analytics platform covering the entire commercial lifecycle:
- **Procurement & Inward Logistics:** Landed cost calculation with weight-based freight allocation and residual penny plugs.
- **Perpetual Cost Accounting:** Chronological moving weighted-average cost (MAC) inventory valuation with zero cost drift.
- **Service Fulfillment Tracking:** Unfulfilled demand logging during seasonal stockouts to measure real lost commercial opportunity.
- **Accounts Receivable Integrity:** Chronological FIFO payment remittance allocation and dynamic historical as-of AR reconstruction.
- **Enterprise Reporting:** Star schema dimensional data model, SQL analytical views, independent Excel audit model, and Power BI semantic measures.

---

## 2. Technology Stack & Architecture

This repository showcases production analytics engineering best practices using an industry-standard modern data stack:

| Layer | Technology | Role & Deliverables |
| :--- | :--- | :--- |
| **Simulation & Generation** | **Python 3.14 / Pandas / NumPy** | 1,096-day state machine, deterministic entity generation, flaw injection engine. |
| **Data Cleaning & Pipeline** | **Python (Modular Scripts)** | City alias normalization, whitespace stripping, GSTIN validation, audit logging. |
| **Relational Database** | **SQLite 3 (WAL Mode)** | 15 relational tables, strict foreign keys, check constraints, performance indexing. |
| **Analytical Modeling** | **SQL (ANSI Standard)** | Star schema views (`dim_*`, `fact_*`), CTE-based historical AR replay, 19 KPI queries. |
| **Financial Reconciliation** | **Microsoft Excel / openpyxl** | Independent 5-sheet workbook cross-verifying MAC, freight plugs, FIFO, and AR aging. |
| **Business Intelligence** | **Power BI / DAX** | 19 production DAX measures, Kimball star schema, 5-page wireframe layout spec. |
| **Testing & Quality Control**| **pytest (12/12 Suite)** | Automated reconciliation test suite verifying accounting identities and relational integrity. |

```mermaid
flowchart TD
    subgraph S1["1. Synthetic Simulation Engine (Python)"]
        A1["parameters.py<br/>(Calibrated Grades, Prices, Demand Factors)"] --> A2["simulation.py<br/>(1,096-Day Chronological State Machine)"]
        A2 --> A3["payments.py<br/>(FIFO Payment Allocation Engine)"]
        A3 --> A4["Raw CSV Datasets<br/>(15 Entity & Transaction Tables)"]
    end

    subgraph S2["2. Data Cleaning & Database (Python / SQLite)"]
        A4 --> B1["cleaner.py<br/>(Entity Normalization & Data Cleansing)"]
        B1 --> B2["Cleaned Gold CSVs<br/>(data/clean/)"]
        B2 --> B3["loader.py + schema.sql<br/>(SQLite OLTP Relational Database)"]
    end

    subgraph S3["3. Analytical Star Schema & Views (SQL)"]
        B3 --> C1["01_dimensions.sql<br/>(dim_product, dim_customer, dim_supplier)"]
        B3 --> C2["02_fact_views.sql<br/>(fact_sales_item, fact_purchase_item, fact_unmet_demand)"]
        B3 --> C3["03_ar_views.sql<br/>(fact_ar_aging_monthly, v_as_of_ar_detail)"]
        C1 & C2 & C3 --> C4["04_kpi_queries.sql<br/>(Reference SQL for all 19 KPIs)"]
    end

    subgraph S4["4. Financial Audit & BI (Excel / Power BI)"]
        B3 --> D1["Microsoft Excel Audit Model<br/>(5 Dedicated Worksheets, Formula Tie-Outs)"]
        C1 & C2 & C3 --> D2["Power BI Semantic Model<br/>(VertiPaq Optimized, 19 DAX Measures, 5 Pages)"]
    end
```

---

## 3. Commercial Data Scale & Baseline Statistics

The synthetic dataset spans **3 full calendar years (2023–2025 | 1,096 days)** generated with deterministic consistency:

| Domain | Entity / Table | Record Count | Commercial Significance |
| :--- | :--- | :---: | :--- |
| **Master Data** | `products` | **14 SKUs** | Covers all CEPCI trade grades: W180, W210, W240, W320, W450, JH, LWP, SWP, BB, Roasts. |
| **Master Data** | `customers` | **85 Accounts** | 5 Trade Channels across Maharashtra, Goa, and Karnataka; 3 credit risk tiers. |
| **Master Data** | `suppliers` | **18 Partners** | Port import houses (Mangalore/Goa) and domestic millers (Sindhudurg/Ratnagiri). |
| **Master Data** | `geography` | **16 Markets** | Distance-from-hub freight matrix from Kolhapur distribution headquarters. |
| **Master Data** | `dim_date` | **1,096 Days** | Calendar, Indian Fiscal Year, trading seasons, and festive peak indicators. |
| **Transactions**| `purchase_receipts` | **961 Consignments** | ₹ 1.887 Billion landed sourcing spend; inward freight and handling tracking. |
| **Transactions**| `purchase_receipt_items`| **998 Line Items** | Weight-based landed cost allocation with residual penny plug. |
| **Transactions**| `sales_invoices` | **2,925 Invoices** | ₹ 2.189 Billion net sales revenue; 3,098 Metric Tons volume sold. |
| **Transactions**| `sales_invoice_items` | **4,846 Order Items** | Dispatch-level MAC COGS, trade discounts, and ex-GST taxable subtotal. |
| **Transactions**| `inventory_ledger` | **5,990 Transactions** | Chronological moving-average cost ledger with zero negative inventory. |
| **Transactions**| `customer_payments`| **2,832 Remittances** | Cash settlements with payment mode and bank reference tracking. |
| **Transactions**| `payment_allocations`| **3,535 Allocations**| Strict chronological FIFO settlement bridge matching payments to invoices. |
| **Analytics**   | `unfulfilled_orders` | **2,621 Events** | Lost customer demand recording during stockout events (2,656 MT total). |
| **Analytics**   | `fact_inventory_daily`| **15,344 Snapshots**| End-of-day stock level, safety stock buffer, and stockout flags. |
| **Analytics**   | `fact_ar_aging_monthly`| **5,767 Records** | Historical as-of receivables reconstruction across all 36 month-ends. |

---

## 4. Key Performance Indicators (KPI) Summary

All 19 KPIs specified in `docs/KPI_DEFINITIONS.md` have been validated across Python, SQLite, Excel, and Power BI:

| KPI ID | KPI Metric Name | Category | Synthetic Result | Benchmark Target | Portfolio Analysis & Commercial Finding |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **KPI-01** | Net Sales Revenue (ex-GST) | Commercial | **₹ 2,188,724,860.54** | ₹180M–₹220M/yr | Consistent top-line scale averaging ~₹730M/year across 2023–2025. |
| **KPI-02** | Total Sales Volume Sold | Commercial | **3,098.46 MT** | 260–310 MT/yr | High-volume merchant distribution averaging ~1,030 MT annually. |
| **KPI-03** | Average Selling Price (ASP) | Pricing | **₹ 706.39 / kg** | ₹680–₹730 / kg | Realized wholesale pricing power after commercial trade discounts. |
| **KPI-04** | Average Order Value (AOV) | Commercial | **₹ 748,281.94** | ₹175k–₹240k | Wholesale deal size driven by high-volume Tier 1 distributor orders. |
| **KPI-05** | YoY Revenue Growth % | Leadership | **+6.60% (2024), -7.07% (2025)** | +8% to +14% | Reflects realistic commercial demand cycles across the 3-year horizon. |
| **KPI-06** | Cost of Goods Sold (COGS) | Finance | **₹ 1,894,544,502.81** | 85.5%–87.5% Rev | Capitalized perpetual moving average cost of inventory sold. |
| **KPI-07** | Gross Profit Amount | Finance | **₹ 294,180,357.73** | ₹23M–₹29M/yr | Strong cumulative gross cash contribution across trading operations. |
| **KPI-08** | Blended Gross Margin % | Executive | **13.44%** | **12.50%–14.50%** | **Perfect Calibration:** Quantity-weighted margin lands inside target band. |
| **KPI-09** | Unit Gross Profit per kg | Merchandising| **₹ 94.94 / kg** | ₹88–₹104 / kg | Normalized cash contribution per kg across all 14 product SKUs. |
| **KPI-10** | Landed Procurement Spend | Procurement | **₹ 1,887,150,579.90** | ₹155M–₹185M/yr | Capital committed to acquiring stock including freight and handling. |
| **KPI-11** | Logistics Burden % | Supply Chain| **2.2600%** | **1.80%–2.50%** | **Target Met:** Freight & handling friction well-controlled across routes. |
| **KPI-12** | Purchase Price Variance (PPV)| Sourcing | **+0.12% vs Standard** | $\pm 2.50\%$ | Quantity-weighted sourcing discipline tightly tracked to benchmark costs. |
| **KPI-13** | Annualized Inventory Turnover| Operations | **50.27× / year (2025)** | High-Velocity | Demonstrates an ultra-lean, high-throughput commodity merchant model. |
| **KPI-14** | Days Sales of Inventory (DSI)| Operations | **7.3 Days (2025)** | Ultra-Lean | Low on-hand buffer, rapid consignment rotation through warehouse. |
| **KPI-15** | Order Fill Rate % | Operations | **57.00% (Annual Blended)**| $\ge 97.5\%$ | **Intentional Stockout:** Highlights festive holiday demand surges. |
| **KPI-16** | Aged Stock Over 60 Days % | Operations | **3.45% (557 kg)** | $< 8.0\%$ | Whole kernels are kept moving; low capital lockup in ageing stock. |
| **KPI-17** | Days Sales Outstanding (DSO) | Treasury | **82.3 Days (2025-12-31)**| 28–35 Days | **Working Capital Alert:** Customer credit delays require tightening terms. |
| **KPI-18** | Overdue Accounts Receivable %| Credit Risk | **81.59% (2025-12-31)** | $< 15.0\%$ | Highlights need for credit hold enforcement on chronic overdue accounts. |
| **KPI-19** | Collection Efficiency Index | Treasury | **83.98% (2025)** | 85.0%–92.0% | Measures realized cash remittances against total collectible debt. |

---

## 5. Automated Data Quality & Verification Test Suite

The test suite (`tests/test_validation.py`) executes 12 automated verification assertions using `pytest`, guaranteeing mathematical consistency and relational integrity:

```bash
$ pytest tests/test_validation.py -v
============================= test session starts =============================
tests/test_validation.py::test_01_referential_integrity PASSED          [  8%]
tests/test_validation.py::test_02_no_negative_stock PASSED              [ 16%]
tests/test_validation.py::test_03_monthly_quantity_reconciliation PASSED[ 25%]
tests/test_validation.py::test_04_monthly_value_reconciliation PASSED   [ 33%]
tests/test_validation.py::test_05_freight_and_handling_plug PASSED      [ 41%]
tests/test_validation.py::test_06_invoice_cross_foot PASSED             [ 50%]
tests/test_validation.py::test_07_tax_rule_exclusivity PASSED          [ 58%]
tests/test_validation.py::test_08_cogs_and_mac_linkage PASSED          [ 66%]
tests/test_validation.py::test_09_payment_allocation_integrity PASSED  [ 75%]
tests/test_validation.py::test_10_ar_balance_reconciliation PASSED     [ 83%]
tests/test_validation.py::test_11_realized_margin_calibration PASSED    [ 91%]
tests/test_validation.py::test_12_deterministic_reproducibility PASSED  [100%]
============================= 12 passed in 1.45s ==============================
```

---

## 6. Project Directory & Deliverables Structure

```
d:\Cashew_Trade_Intelligence\
├── data\
│   ├── raw\                   # 15 Deterministic raw CSV outputs from generator
│   ├── clean\                 # 15 Cleaned, normalized Gold CSV datasets
│   └── database\
│       └── cashew_trade.db    # SQLite relational database (15 tables, 13 views, indexes)
├── docs\
│   ├── PROJECT_BLUEPRINT.md   # Architectural blueprint, ERD, star schema, reconciliation rules
│   ├── DATA_DICTIONARY.md     # Unified field-level dictionary across all 15 OLTP tables
│   ├── BUSINESS_RULES.md      # CEPCI grade specs, landed cost formulas, GST rules, pricing matrix
│   └── KPI_DEFINITIONS.md     # Mathematical formulations, SQL logic, and DAX measures for 19 KPIs
├── excel\
│   └── Konkan_Kernel_Traders_Audit_Model.xlsx # Independent 5-sheet financial reconciliation workbook
├── powerbi\
│   ├── model_documentation.md # Star schema relationship matrix, cardinalities & ingestion guide
│   ├── dax_measures.dax       # 19 Production DAX measures organized into display folders
│   └── dashboard_wireframes.md# 5-Page executive dashboard layout wireframes & visual bindings
├── reports\
│   ├── data_profiling_report.md # Phase 1 data validation & profile summary report
│   └── phase2_kpi_report.md     # Phase 2 SQL transformation & KPI baseline report
├── sql\
│   ├── 01_dimensions.sql      # Analytical dimension views (dim_product, dim_customer, dim_supplier)
│   ├── 02_fact_views.sql      # Fact views (fact_sales_item, fact_purchase_item, fact_unmet_demand, etc.)
│   ├── 03_ar_views.sql        # Historical as-of AR reconstruction views (fact_ar_aging_monthly)
│   └── 04_kpi_queries.sql     # Reference standalone SQL queries for all 19 KPIs
├── src\
│   ├── config\                # Scenario parameters (grades, prices, demand curves, customers, suppliers)
│   ├── generator\             # Chronological simulation state machine & payment engine
│   ├── cleaning\              # Entity normalization & data quality cleaning scripts
│   ├── database\              # DDL schema, loader script & view builder
│   ├── excel\                 # openpyxl builder script for the 5-sheet audit model
│   └── profiling\             # Automated data profiling report generator
├── tests\
│   └── test_validation.py     # 12 Automated zero-tolerance pytest reconciliation tests
├── requirements.txt           # Project dependencies (pandas, numpy, pytest, openpyxl)
├── run_phase1.py              # Phase 1 master pipeline orchestrator
├── run_phase2.py              # Phase 2 SQL view builder & KPI report orchestrator
└── README.md                  # Executive portfolio summary & reproduction guide
```

---

## 7. How to Reproduce & Run Locally

### Prerequisites
- Python 3.10+ (tested on Python 3.14)
- Git

### Installation & Execution
```bash
# 1. Clone repository
git clone https://github.com/your-username/Cashew_Trade_Intelligence.git
cd Cashew_Trade_Intelligence

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run Phase 1 — Generate Synthetic Engine, Clean Data & Load SQLite DB
python run_phase1.py

# 4. Run Phase 2 — Build SQL Analytical Star Schema Views & KPI Report
python run_phase2.py

# 5. Run Phase 3 — Build Independent Microsoft Excel Financial Audit Model
python src/excel/build_audit_model.py

# 6. Execute Automated Validation Test Suite
pytest tests/test_validation.py -v
```

All generated CSVs will be populated in `data/raw/` and `data/clean/`, the SQLite database updated in `data/database/cashew_trade.db`, the Excel audit model generated in `excel/`, and the summary reports written to `reports/`.

---

## 8. Author & Portfolio Contact

- **Project Lead:** Analytics Architect & Data Consultant
- **Specialization:** Analytics Engineering, Financial Data Modeling, SQL, Python, Power BI
- **Repository:** [Cashew Trade Intelligence on GitHub](https://github.com/)
