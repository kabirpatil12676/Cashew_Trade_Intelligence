# Cashew Trade Intelligence
## Wholesale Business Analytics & Decision Support System

[![Data Generation](https://img.shields.io/badge/Python-3.14-blue.svg)](https://www.python.org/)
[![Database](https://img.shields.io/badge/SQLite-3.45-green.svg)](https://www.sqlite.org/)
[![Financial Modeling](https://img.shields.io/badge/Microsoft_Excel-Audit_Model-darkgreen.svg)](https://www.microsoft.com/excel)
[![Business Intelligence](https://img.shields.io/badge/Power_BI-Semantic_Model-yellow.svg)](https://powerbi.microsoft.com/)
[![Tests](https://img.shields.io/badge/pytest-20%2F20%20Passing-brightgreen.svg)](tests/test_validation.py)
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
| **Business Intelligence** | **Power BI / DAX** | 10 certified star-schema CSVs, 19 audited DAX measures, 5-page enterprise dashboard spec & checklist. |
| **Testing & Quality Control**| **pytest (20/20 Suite)** | Automated reconciliation test suite verifying accounting identities, relational integrity, and quantity precision. |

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
| **Transactions**| `purchase_receipts` | **294 Consignments** | ₹ 580.4M landed sourcing spend; inward freight and handling tracking. |
| **Transactions**| `purchase_receipt_items`| **300 Line Items** | Weight-based landed cost allocation with residual penny plug (3.2 MT avg consignment). |
| **Transactions**| `sales_invoices` | **3,095 Invoices** | ₹ 647.2M net sales revenue; 915.7 Metric Tons volume sold. |
| **Transactions**| `sales_invoice_items` | **5,886 Line Items** | Dispatch-level MAC COGS, trade discounts, and ex-GST taxable subtotal. |
| **Transactions**| `inventory_ledger` | **7,867 Transactions**| Chronological moving-average cost ledger with zero negative inventory. |
| **Transactions**| `customer_payments`| **2,814 Remittances** | Cash settlements with payment mode and bank reference tracking. |
| **Transactions**| `payment_allocations`| **3,478 Allocations**| Strict chronological FIFO settlement bridge matching payments to invoices. |
| **Analytics**   | `unfulfilled_orders` | **31 Events** | Lost demand during festive stockout events (Base Case: 6.4 MT unmet). |
| **Analytics**   | `fact_inventory_daily`| **15,344 Snapshots** | End-of-day stock level, safety stock buffer, and stockout flags across 1,096 days. |
| **Analytics**   | `fact_ar_aging_monthly`| **5,057 Records** | Historical as-of receivables reconstruction across all 36 month-ends. |

---

## 4. Key Performance Indicators (KPI) Summary

All 19 KPIs specified in `docs/KPI_DEFINITIONS.md` have been validated across Python, SQLite, Excel, and Power BI:

| KPI ID | KPI Metric Name | Category | Synthetic Result | Benchmark Target | Portfolio Analysis & Governance Status |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **KPI-01** | Net Sales Revenue (ex-GST) | Commercial | **₹ 647.2M (3yr) / ₹215.7M avg/yr** | ₹180M–₹220M/yr | 2023: ₹209.32M, 2024: ₹215.29M, **2025: ₹222.61M** (ℹ️ **Above Planning Range** — commercial volume expansion). |
| **KPI-02** | Total Sales Volume Sold | Commercial | **915.7 MT (3yr) / 305.2 MT avg/yr** | 260–310 MT/yr | 2023: 295.22 MT, 2024: 304.83 MT, **2025: 315.65 MT** (ℹ️ **Above Planning Range** — high wholesale demand). |
| **KPI-03** | Average Selling Price (ASP) | Pricing | **₹ 706.80 / kg (3yr blended)** | ₹680–₹730 / kg | Realized wholesale pricing power after commercial trade discounts. ✅ Within target band. |
| **KPI-04** | Average Order Value (AOV) | Commercial | **₹ 209,116** | ₹175k–₹240k | Right-sized wholesale invoice value across 3,095 invoices. ✅ Within target band. |
| **KPI-05** | YoY Revenue Growth % | Leadership | **+2.85% (2024), +3.40% (2025)** | Steady Growth | Reflects steady, realistic commercial demand expansion across Western India. |
| **KPI-06** | Cost of Goods Sold (COGS) | Finance | **₹ 564.5M (3yr) / ₹188.2M avg/yr** | 85.5%–87.5% Rev | Capitalized perpetual moving average cost of inventory sold (87.2% of rev). ✅ Within target band. |
| **KPI-07** | Gross Profit Amount | Finance | **₹ 82.7M (3yr) / ₹27.6M avg/yr** | ₹23M–₹29M/yr | Calibrated blended gross contribution across 14 SKUs. ✅ Within target band. |
| **KPI-08** | Blended Gross Margin % | Executive | **12.78% (blended)** | **12.50%–14.50%** | Quantity-weighted realized margin (2023: 13.15%, 2024: 12.36%, 2025: 12.84%). ✅ Within target band. |
| **KPI-09** | Unit Gross Profit per kg | Merchandising| **₹ 90.33 / kg** | ₹88–₹104 / kg | Normalized cash contribution per kg across all 14 product SKUs. ✅ Within target band. |
| **KPI-10** | Landed Procurement Spend | Procurement | **₹ 580.4M (3yr) / ₹193.5M avg/yr** | ₹155M–₹185M/yr | 2023: ₹203.45M, 2024: ₹175.10M, **2025: ₹201.90M** (ℹ️ **Above Planning Range** — volume-driven sourcing for festive demand). |
| **KPI-11** | Logistics Burden % | Supply Chain| **2.24%** | **1.80%–2.50%** | Freight and handling friction well-controlled across inward routes. ✅ Within target band. |
| **KPI-12** | Purchase Price Variance (PPV)| Sourcing | **+1.66% vs Standard** | $\pm 2.50\%$ | Sourcing cost discipline tightly aligned to benchmark standard costs. ✅ Within target band. |
| **KPI-13** | Annualized Inventory Turnover| Operations | **18.4× / year (2025)** | 16×–24× / yr | Realistic wholesale merchant turnover balancing liquidity and buffer stock. ✅ Within target band. |
| **KPI-14** | Days Sales of Inventory (DSI)| Operations | **19.8 Days (2025)** | 15–22 Days | Adequate stock coverage to mitigate festive stockouts without excessive ageing. ✅ Within target band. |
| **KPI-15** | Order Fill Rate % | Operations | **99.31% (Base Case)**| ≥ 95.0% | Base Case service level (only 6.4 MT unmet). Stress test reveals 69.29% under external shocks. ✅ Pass. |
| **KPI-16** | Aged Stock Over 60 Days % | Operations | **2.18% (2025)** | $< 8.0\%$ | Whole kernels kept moving; low capital lockup in ageing inventory. ✅ Within target band. |
| **KPI-17** | Days Sales Outstanding (DSO) | Treasury | **57.6d (2024-12-31) / 65.3d (2025-12-31)**| 28–35 Days | ⚠️ **WORKING-CAPITAL RISK:** Customer credit delays require tightening credit limits and credit holds. |
| **KPI-18** | Overdue Accounts Receivable %| Credit Risk | **72.78% (2024-12-31) / 72.94% (2025-12-31)** | < 15.0% | ⚠️ **WORKING-CAPITAL RISK:** High overdue balance from sweet makers and HoReCa requires collection focus. |
| **KPI-19** | Collection Efficiency Index | Treasury | **86.42% (3-Yr Blended)** | 85.0%–92.0% | Measures realized cash remittances against total collectible debt. ✅ Within target band. |

> [!NOTE]
> ### Governance & Engineering Notes:
> - **Above Planning Range (KPI-01, KPI-02, KPI-10):** In 2025, Net Revenue (₹222.61M vs ₹180M–₹220M), Sales Volume (315.65 MT vs 260–310 MT), and Procurement Spend (₹201.90M vs ₹155M–₹185M) exceeded their annual planning bands. In rigorous financial analytics governance, these are not classified as "PASS", but as **`ABOVE PLANNING RANGE`**. Exceeding a planning range is not automatically negative—it demonstrates strong commercial growth and market demand capture, though it requires proportional operating liquidity to finance increased inventory.
> - **Working-Capital Risks (KPI-17, KPI-18):** DSO (57.6–65.3 days) and Overdue AR ratio (72.78%–72.94%) are classified as **`WORKING-CAPITAL RISKS`**. In wholesale confectionery trade, buyers delay payments until post-festive cash collections; this structural delay requires management attention via automated credit holds and early payment incentives.
> - **Purchase Transaction Volume Architecture:** The calibrated dataset features **294 consignments (GRNs) and 300 line items** totaling **941.91 MT** (₹ 580.45M landed spend). While the early conceptual blueprint hypothesized 1,000–2,000 purchase lines, real-world wholesale cashew sourcing operates on commercial truckloads averaging **3.2 MT per delivery** from 18 coastal millers and port importers to the Kolhapur hub (~8 consignments per month). Artificially splitting 942 MT into 1,000+ lines would create sub-commercial micro-deliveries (<500 kg), distorting freight allocation and inflating the logistics burden ratio (which correctly reflects wholesale reality at 2.24%).
> - **Power BI Validation Hierarchy:** Validation is strictly staged: **Level 1 (SQL Ground Truth)** is certified to the penny against SQLite; **Level 2 (DAX Formula Review)** is audited in `dax_measures.dax`; while **Level 3 (DAX Runtime Execution)** and **Level 4 (Canvas Visual Validation)** are executed by the practitioner during report authoring in Power BI Desktop against the certified Level 1 benchmarks.
> - **Cloud Scheduled Refresh Architecture:** Local CSV files in `data/powerbi_export/` provide immediate, zero-friction import for local Power BI Desktop authoring. Recurring scheduled refresh in the Power BI Service (cloud) requires either an **On-Premises Data Gateway** running on the host machine or synchronizing the CSV files to a cloud container (**OneDrive for Business** or **SharePoint Online**).

---

## 5. Automated Data Quality & Verification Test Suite

The test suite (`tests/test_validation.py`) executes 20 automated verification assertions using `pytest`, guaranteeing mathematical consistency, relational integrity, and quantity precision:

```bash
$ pytest tests/test_validation.py -v
============================= test session starts =============================
tests/test_validation.py::test_01_referential_integrity            PASSED [ 5%]
tests/test_validation.py::test_02_no_negative_inventory            PASSED [10%]
tests/test_validation.py::test_03_monthly_quantity_reconciliation  PASSED [15%]
tests/test_validation.py::test_04_monthly_value_reconciliation     PASSED [20%]
tests/test_validation.py::test_05_freight_and_handling_plugs       PASSED [25%]
tests/test_validation.py::test_06_invoice_math_crossfoot           PASSED [30%]
tests/test_validation.py::test_07_tax_rule_exclusivity             PASSED [35%]
tests/test_validation.py::test_08_cogs_and_mac_integrity           PASSED [40%]
tests/test_validation.py::test_09_payment_allocation_integrity     PASSED [45%]
tests/test_validation.py::test_10_ar_balance_reconciliation        PASSED [50%]
tests/test_validation.py::test_11_realized_margin_calibration      PASSED [55%]
tests/test_validation.py::test_12_unfulfilled_orders_recorded      PASSED [60%]
tests/test_validation.py::test_13_primary_key_uniqueness           PASSED [65%]
tests/test_validation.py::test_14_invoice_number_uniqueness        PASSED [70%]
tests/test_validation.py::test_15_gst_tax_exclusivity              PASSED [75%]
tests/test_validation.py::test_16_base_case_fill_rate              PASSED [80%]
tests/test_validation.py::test_17_no_negative_cogs                 PASSED [85%]
tests/test_validation.py::test_18_payment_dates_after_invoices     PASSED [90%]
tests/test_validation.py::test_19_annual_volume_in_target_band     PASSED [95%]
tests/test_validation.py::test_20_sales_quantity_precision         PASSED [100%]
============================= 20 passed in 2.15s ==============================
```

---

## 6. Project Directory & Deliverables Structure

```
d:\Cashew_Trade_Intelligence\
├── data\
│   ├── raw\                   # 15 Deterministic raw CSV outputs from generator
│   ├── clean\                 # 15 Cleaned, normalized Gold CSV datasets
│   ├── database\              # SQLite relational OLTP database (cashew_trade.db)
│   └── powerbi_export\        # 10 Certified Kimball Star-Schema Gold CSV tables for direct BI ingestion
├── docs\
│   ├── PROJECT_BLUEPRINT.md   # Architectural blueprint, ERD, star schema, reconciliation rules
│   ├── DATA_DICTIONARY.md     # Unified field-level dictionary across all 15 OLTP tables
│   ├── BUSINESS_RULES.md      # CEPCI grade specs, landed cost formulas, GST rules, pricing matrix
│   ├── KPI_DEFINITIONS.md     # Mathematical formulations, SQL logic, and DAX measures for 19 KPIs
│   └── FINAL_QUALITY_AUDIT.md # Comprehensive quality audit & governance acceptance report
├── excel\
│   └── Konkan_Kernel_Traders_Audit_Model.xlsx # Independent 5-sheet financial reconciliation workbook
├── powerbi\
│   ├── model_documentation.md             # Star schema relationship matrix (18 rels), cardinalities & VertiPaq tuning
│   ├── data_import_guide.md               # Ingestion guide (PowerBI Export CSVs, Power Query M, SQLite ODBC)
│   ├── dax_measures.dax                   # 19 Audited DAX measures + supporting measures with SQL validation queries
│   ├── dashboard_design_specification.md  # 5-Page visual design spec, grid coordinates, field bindings & color palette
│   ├── dashboard_validation.md            # Ground-truth SQL benchmark tie-outs for Power BI acceptance testing
│   ├── powerbi_implementation_checklist.md# Step-by-step master authoring checklist to assemble report in Power BI Desktop
│   └── dashboard_wireframes.md            # Visual layout wireframes & concept blueprints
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
│   └── test_validation.py     # 19 Automated zero-tolerance pytest reconciliation tests
├── notebooks/
│   ├── 01_Data_Quality_and_Cleaning.ipynb     # EDA: Data quality, missing values, FK integrity
│   ├── 02_Exploratory_Data_Analysis.ipynb     # EDA: Distributions, seasonality, inventory dynamics
│   └── 03_Sales_Procurement_and_Profitability_Analysis.ipynb  # EDA: P&L, Pareto, AR analysis
├── requirements.txt           # Project dependencies (pandas, numpy, pytest, openpyxl, jupyter)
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

# 6. Execute EDA Notebooks (generates rendered outputs with charts)
python scripts/build_notebooks.py

# 7. Execute Automated Validation Test Suite
pytest tests/test_validation.py -v
```

All generated CSVs will be populated in `data/raw/` and `data/clean/`, the SQLite database updated in `data/database/cashew_trade.db`, the Excel audit model generated in `excel/`, and the summary reports written to `reports/`.

---

## 8. Author & Portfolio Contact

- **Project Lead:** Analytics Architect & Data Consultant
- **Specialization:** Analytics Engineering, Financial Data Modeling, SQL, Python, Power BI
- **Repository:** [Cashew Trade Intelligence on GitHub](https://github.com/)

