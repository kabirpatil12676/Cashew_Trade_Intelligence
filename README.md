# Cashew Trade Intelligence

**End-to-End Wholesale Trading Analytics, Financial Reconciliation & Power BI Decision Support System**

[![Python 3.14](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![SQLite 3.50](https://img.shields.io/badge/SQLite-3.50-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Power BI](https://img.shields.io/badge/Power_BI-5_Pages%20%7C%2040_DAX-F2C811?logo=powerbi&logoColor=black)](powerbi/Report.pbix)
[![pytest](https://img.shields.io/badge/pytest-20%2F20%20Passing-2EA44F)](tests/test_validation.py)

Cashew Trade Intelligence models the complete commercial lifecycle of **Konkan Kernel Traders**, a fictional Kolhapur-based wholesale cashew kernel distributor, from synthetic transaction generation and relational warehousing to Excel financial tie-outs and a five-page Power BI executive dashboard denominated in **₹ Crore (`₹ Cr`)**.

> [!IMPORTANT]
> **Synthetic Data Disclosure:** Every transaction, counterparty, GSTIN, invoice, payment, price, and inventory record in this repository is **100% synthetically generated** using a deterministic pseudorandom simulation engine (`SEED = 42`). **Konkan Kernel Traders** is a fictional entity, and no real-world company, customer, supplier, or market-quote data is included. All KPIs reflect scenario-calibrated demonstration data rather than actual commercial performance.

---

## Executive KPI Snapshot (2023–2025 Base Case)

Absolute monetary values are presented in **₹ Crore (`₹ Cr`)**; unit prices remain in **₹/kg**. All figures are verified directly against [`data/database/cashew_trade.db`](data/database/cashew_trade.db) and the live Power BI semantic model.

| Net Sales Revenue | Gross Profit (Margin) | Sales Volume | Weighted ASP | Landed Procurement | Order Fill Rate |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **₹64.72 Cr** | **₹8.27 Cr (12.78%)** | **915.69 MT** | **₹706.80/kg** | **₹58.04 Cr** | **99.31%** |

| Logistics Burden | Inventory Turnover (3-Yr) | DSI (3-Yr) | Closing Inv. (`2025-12-31`) | Overdue AR Ratio (`2025-12-31`) | Automated Checks |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **2.24%** | **6.61× / yr** | **55.2 days** | **₹3.34 Cr** | **72.94% *(Risk)*** | **20 / 20 Passing** |

### Annual Performance Summary

| Metric | 2023 | 2024 | 2025 | 3-Year Total / Blended |
| :--- | :---: | :---: | :---: | :---: |
| **Net Sales Revenue (ex-GST)** | ₹20.93 Cr | ₹21.53 Cr | ₹22.26 Cr | **₹64.72 Cr** |
| **Gross Profit** | ₹2.75 Cr | ₹2.66 Cr | ₹2.86 Cr | **₹8.27 Cr** |
| **Gross Margin %** | 13.15% | 12.36% | 12.84% | **12.78%** |
| **Sales Volume (MT)** | 295.22 MT | 304.83 MT | 315.65 MT | **915.69 MT** |
| **Landed Procurement Spend** | ₹20.34 Cr | ₹17.51 Cr | ₹20.19 Cr | **₹58.04 Cr** |
| **Inventory Turnover** | 7.15× | 6.37× | 6.39× | **6.61×** |
| **Days Sales of Inventory (DSI)** | 51.0 days | 57.3 days | 57.1 days | **55.2 days** |

*Governance classification:* Calendar-year 2025 sales revenue (₹22.26 Cr vs ₹18–₹22 Cr planning band), sales volume (315.65 MT vs 260–310 MT), and landed procurement spend (₹20.19 Cr vs ₹15.5–₹18.5 Cr) are classified as **`ABOVE PLANNING RANGE`** rather than "PASS"—exceeding a planning band signals demand expansion that also demands commensurate working-capital funding.

---

## Business Problem & Key Questions

Wholesale cashew trading operates on thin merchant margins where profitability is frequently masked by unallocated inbound freight, grade-mix shifts during festive peaks, stockout vs working-capital trade-offs, and delayed credit collections.

This project answers five core executive decision questions:

1. **Executive Health:** How are revenue (`₹ Cr`), gross profit, margin %, and volume evolving across years, seasons, channels, and grades?
2. **Customer & Credit Exposure:** Which customers, regions, and credit tiers drive revenue concentration and margin contribution?
3. **Product & Pricing Economics:** Which CEPCI cashew grades deliver margin dollars vs margin %, and how do realized prices (`₹/kg`) compare against COGS?
4. **Procurement & Supplier Risk:** How concentrated is supplier spend, how much freight/handling burden (`%`) adds to landed cost, and where does purchase price variance (PPV) occur?
5. **Inventory & Working Capital:** Is closing stock balanced against safety buffers, how much stock is aged past 60 days, and what share of open receivables is overdue?

---

## Technology Stack

| Layer | Technology | Role & Ownership |
| :--- | :--- | :--- |
| **Simulation & ETL** | Python 3.14, Pandas, NumPy | Deterministic 1,096-day wholesale state machine (`SEED = 42`), FIFO payment allocator, raw-to-clean entity normalization, and Gold CSV export (`%.2f` precision). |
| **Relational Warehouse** | SQLite 3.50 | 15 normalized OLTP tables with foreign keys, check constraints, and indexes (`data/database/cashew_trade.db`). |
| **Semantic SQL Layer** | SQL (SQLite) | 13 analytical views (`dim_*`, `fact_*`, `v_*`) including CTE-based historical as-of AR replay and standalone KPI validation queries. |
| **Financial Audit Workbook** | Microsoft Excel, `openpyxl` | Independent 5-sheet formula-driven workbook cross-verifying perpetual MAC, weight-based freight plugs, FIFO payment allocation, and historical AR aging. |
| **BI & Semantic Modeling** | Power BI Desktop, DAX | 5-page [`powerbi/Report.pbix`](powerbi/Report.pbix) with star-schema relationships, 40 live DAX measures (including 9 numeric `₹ Cr` presentation measures), and zero `FORMAT()` text conversions. |
| **Automated QA** | `pytest` | 20 reconciliation tests validating referential integrity, non-negative stock, invoice math, GST exclusivity, MAC/COGS, FIFO allocations, fill rate, and export precision. |
| **Exploratory Analysis *(Optional)*** | Jupyter, Matplotlib, Seaborn | 3 scripted EDA notebooks generated via `scripts/build_notebooks.py` (requires optional visualization packages outside `requirements.txt`). |

---

## Architecture & Data Workflow

```mermaid
flowchart TD
    subgraph S1["1. Synthetic Data Engine (Python)"]
        P["src/config/parameters.py<br/>Grades, Pricing, Seasonality (SEED = 42)"] --> SIM["src/generator/simulation.py<br/>1,096-Day State Machine"]
        SIM --> PAY["src/generator/payments.py<br/>FIFO Payment Remittance Engine"]
        PAY --> RAW["data/raw/<br/>15 Raw CSVs"]
    end

    subgraph S2["2. Cleaning & Relational Warehouse (Python + SQLite)"]
        RAW --> CLN["src/cleaning/cleaner.py<br/>Normalization & Cleansing"]
        CLN --> CLEAN["data/clean/<br/>15 Clean CSVs"]
        CLEAN --> DB["data/database/cashew_trade.db<br/>15 Tables (SQLite 3.50)"]
    end

    subgraph S3["3. Star Schema & Analytical SQL"]
        DB --> V1["sql/01_dimensions.sql<br/>dim_product · dim_customer · dim_supplier"]
        DB --> V2["sql/02_fact_views.sql<br/>fact_sales_item · fact_purchase_item · fact_unmet_demand"]
        DB --> V3["sql/03_ar_views.sql<br/>fact_ar_aging_monthly · v_as_of_ar_detail"]
        V1 & V2 & V3 --> EXP["scripts/export_powerbi_data.py<br/>10 Gold CSVs (%.2f Precision)"]
        V1 & V2 & V3 --> KPI["sql/04_kpi_queries.sql<br/>SQL Ground-Truth Queries"]
    end

    subgraph S4["4. Validation, Audit & Reporting"]
        DB --> XLS["excel/Konkan_Kernel_Traders_Audit_Model.xlsx<br/>5-Sheet Formula Reconciliation"]
        DB --> TST["tests/test_validation.py<br/>pytest (20 / 20 Passing)"]
        EXP --> PBI["powerbi/Report.pbix<br/>5-Page Dashboard · 40 DAX Measures · ₹ Cr Layer"]
    end
```

---

## Five-Page Power BI Dashboard Showcase

Built in [`powerbi/Report.pbix`](powerbi/Report.pbix) (`1920×1080`, Fluent theme) using a dedicated numeric **`₹ Cr` presentation layer** (`DIVIDE([Base Measure], 10000000)`, custom format `₹ #,##0.00 "Cr"`, chart display units set to `None`). All monetary base measures remain intact.

### 1. Executive Overview
![Executive Overview Power BI dashboard showing KPI cards in INR Crore, monthly revenue and gross profit trend, product grade profitability, and revenue by sales channel](assets/screenshots/01_executive_overview.png)
- **Visuals:** KPI cards (`Net Sales Revenue`, `Cost of Goods Sold`, `Gross Profit` in `₹ Cr`; `Sales Volume (MT)`, `Gross Margin %`, `ASP (₹/kg)`), 36-month `Monthly Revenue & Gross Profit` trend (`₹ Cr`), `Product Grade Profitability` (`₹ Cr`), and `Revenue by Sales Channel` (`₹ Cr`).
- **Focus:** Top-line trajectory, festive surges, and channel/grade profitability at a glance.

### 2. Sales & Customer Intelligence
![Sales and Customer Intelligence Power BI dashboard showing top 10 customers by revenue in INR Crore, revenue by region, and revenue by customer credit tier](assets/screenshots/02_sales_customer_intelligence.png)
- **Visuals:** `Top 10 Customers by Revenue` (Top N filter, sort, values, and tooltips all bound to `₹ Cr` measures), `Revenue by Region` (`₹ Cr`), and `Revenue by Customer Credit Tier` donut (`₹ Cr`) with `Gross Profit Cr`, `Gross Margin %`, and `Customer Count` tooltips.
- **Focus:** Customer concentration, regional footprint, and credit-tier exposure.

### 3. Product & Pricing Intelligence
![Product and Pricing Intelligence Power BI dashboard showing revenue by cashew grade in INR Crore, gross margin, average selling price in INR per kg, and grade-level performance matrix in INR](assets/screenshots/03_product_pricing_intelligence.png)
- **Visuals:** `Net Sales Revenue` & `Gross Profit` (`₹ Cr`), `Sales Volume (MT)`, `ASP (₹/kg)`, `Gross Margin %` KPIs; `Revenue by Cashew Grade` (`₹ Cr`), `Gross Margin by Cashew Grade`, `Average Selling Price by Cashew Grade` (`₹/kg`) with `₹ Cr` tooltips; and `Grade-Level Commercial Performance` matrix.
- **Unit note:** The **Grade-Level Commercial Performance** matrix intentionally retains detailed **INR** values for exact line-item reconciliation.

### 4. Procurement & Supplier Intelligence
![Procurement and Supplier Intelligence Power BI dashboard showing landed procurement spend in INR Crore, monthly trend, top 10 suppliers, weighted landed cost in INR per kg, and supplier performance matrix](assets/screenshots/04_procurement_supplier_intelligence.png)
- **Visuals:** `Total Landed Procurement Spend` (`₹ Cr`), `Total Purchase Volume (MT)`, `Active Suppliers`, `Average Landed Cost (₹/kg)`, `PPV (₹/kg)`, `PPV %`, and `Average Realized Lead Time (Days)` KPIs; `Monthly Procurement Spend Trend` (`₹ Cr` with `Total Logistics Friction Spend Cr` tooltip); `Top 10 Suppliers by Procurement Spend` (`₹ Cr` Top N filter and sort); `Weighted Landed Cost by Cashew Grade` (`₹/kg` with `₹ Cr` tooltip); and conditional-formatted `Supplier Performance Matrix`.
- **Focus:** Sourcing spend dynamics, landed-cost efficiency, PPV discipline, and supplier quality/lead-time comparison.

### 5. Inventory & Working Capital
![Inventory and Working Capital Power BI dashboard showing closing inventory and receivables KPIs in INR Crore, daily stock position vs safety stock in kg, historical receivables ageing trend, and FIFO inventory ageing analysis](assets/screenshots/05_inventory_working_capital.png)
- **Visuals:** `Closing Inventory Valuation`, `As-Of Open AR`, and `As-Of Overdue AR` (`₹ Cr`); `Overdue Receivables %`, `DSO`, `DSI`, `Annualized Inventory Turnover`, and `Order Fill Rate %` KPIs; `Daily Stock Position vs Safety Stock` (`kg`, with `Closing Inventory Valuation Cr` tooltip); `Historical Receivables Ageing Trend` (`Open AR Balance Cr`, `₹ Cr`); and `FIFO Inventory Ageing Analysis` (`kg`, Sep–Dec 2025 snapshots).
- **Focus:** Safety-stock adherence, aged-lot monitoring, and historical receivables delinquency.

---

## Verified Business Insights

*All findings below are measured directly from the synthetic SQLite dataset (`2023–2025`). Recommendations are illustrative actions for a comparable real-world wholesale business—not implemented business outcomes.*

### Measured Findings
- **Strong Festive Seasonality:** The 12 festive-peak months (August–November across 2023–2025) averaged **₹3.25 Cr/month** vs **₹1.07 Cr/month** across the remaining 24 months (~3.0× uplift), requiring pre-season buffer building to preserve the **99.31%** base-case fill rate.
- **Volume-vs-Margin Channel Split:** Wholesale & APMC Stockists generated **42.1%** of revenue (₹27.22 Cr, **13.80%** margin) and Sweet & Bakery Chains **35.7%** (₹23.10 Cr, **11.69%** margin). Modern Retail delivered the highest margin (**17.36%**, ₹4.96 Cr), while Food & Snack Manufacturers were lowest (**9.97%**, ₹4.94 Cr).
- **Regional & Customer Spread:** Revenue spanned Maharashtra (**56.3%**, ₹36.46 Cr, 49 accounts), Goa (**24.1%**, ₹15.58 Cr, 18 accounts), and Karnataka (**19.6%**, ₹12.69 Cr, 18 accounts). The top 10 customers represented **26.4%** of net sales.
- **Grade-Mix Economics:** Standard Whole led revenue (₹23.26 Cr, 293.49 MT, **13.72%** GM). Brokens & Splits moved near-equal tonnage (283.42 MT) but at lower revenue and margin (₹17.27 Cr, **10.13%** GM), whereas Premium Whole achieved **16.21%** GM on ₹8.81 Cr.
- **Diversified Supply Base & Controlled Sourcing Friction:** Across 18 active suppliers, the largest single vendor represented **9.32%** of spend, Top 3 **26.14%**, Top 5 **39.98%**, and spend HHI was **613.36** (unconcentrated). Inward freight and handling totaled **₹1.27 Cr** (**2.24%** logistics burden), average landed cost was **₹616.24/kg**, PPV averaged **+1.66%**, and receipt-grain lead time averaged **5.4 days**.
- **Healthy Inventory Turnover, Watch Aged Lots:** Average daily inventory of **₹2.84 Cr** turned **6.61×/yr** (**55.2 days** DSI) with **28** zero-stock SKU-days and **809** under-reorder SKU-days over 15,344 monitored SKU-days. At `2025-12-31`, closing stock was **55,148.02 kg** (`₹3.34 Cr`), of which **11,953.10 kg (21.67%)** sat in >60-day FIFO layers (61–90d: 11,867.23 kg; 91–120d: 85.87 kg).
- **Working-Capital Risk — Receivables Delinquency:** As of `2025-12-31`, **₹3.05 Cr** of **₹4.19 Cr** open receivables (**72.94%**, across 150 open invoices) was past due, virtually unchanged from **72.78%** on `2024-12-31`.

### Illustrative Management Recommendations
- Tighten credit governance (e.g., automated dispatch holds on accounts past due beyond policy thresholds) and evaluate prompt-payment incentives for high-delinquency sweet/bakery and HoReCa segments.
- Prioritize FIFO dispatch of the 61–90d and 91–120d kernel lots to protect freshness and avoid quality markdowns.
- Protect pre-August buffer inventory ahead of the 3× August–November demand surge without over-indexing on lower-margin brokens.
- Reconcile the historical DSO formula before using DSO trend comparisons for treasury policy targets.

---

## Database & Star-Schema Overview

The SQLite database contains **15 relational tables** and **13 analytical views** (`dim_*`, `fact_*`, `v_*`), feeding **10 Gold CSV exports** in [`data/powerbi_export/`](data/powerbi_export/).

| Layer | Table / View | Rows | Grain / Purpose |
| :--- | :--- | :---: | :--- |
| **Master Tables** | `products` | 14 | CEPCI cashew SKUs, grades, standard costs |
| **Master Tables** | `customers` | 85 | Wholesale accounts across 5 channels & 3 credit tiers |
| **Master Tables** | `suppliers` | 18 | Coastal processors, port importers & brokers |
| **Master Tables** | `geography` | 16 | Markets & freight distance from Kolhapur hub |
| **Master Tables** | `dim_date` | 1,096 | Calendar (`2023-01-01`–`2025-12-31`), FY, seasons, festive flags |
| **Transaction Tables** | `purchase_receipts` | 294 | Consignment headers (GRNs; 288 single-line, 6 two-line) |
| **Transaction Tables** | `purchase_receipt_items` | 300 | Line-level landed cost, freight & handling allocations |
| **Transaction Tables** | `sales_invoices` | 3,095 | Invoice headers (GST-inclusive totals & payment terms) |
| **Transaction Tables** | `sales_invoice_items` | 5,886 | Dispatch-level discounts, GST, MAC COGS & gross profit |
| **Transaction Tables** | `inventory_ledger` | 6,368 | Perpetual weighted-average cost movement ledger |
| **Transaction Tables** | `inventory_layers` | 314 | FIFO lot receipt/consumption tracking |
| **Transaction Tables** | `customer_payments` | 2,937 | Inward customer remittances |
| **Transaction Tables** | `payment_allocations` | 3,723 | Chronological FIFO payment-to-invoice bridge |
| **Transaction Tables** | `unfulfilled_orders` | 31 | Stockout unmet-demand events (`6,355.52 kg` total) |
| **Snapshot Table** | `fact_inventory_daily` | 15,344 | Daily end-of-day SKU stock & valuation snapshots |
| **Analytical Views** | `fact_ar_aging_monthly` | 5,057 | Monthly as-of open receivables reconstruction |
| **Analytical Views** | `fact_stock_age_monthly` | 61 | FIFO stock-age snapshots (**Sep–Dec 2025 only**) |

Key star-schema modeling rules enforced in [`powerbi/model_documentation.md`](powerbi/model_documentation.md):
- **Single-direction `1:*` filtering** from conformed dimensions (`dim_date`, `dim_product`, `dim_customer`, `dim_supplier`) to fact tables.
- **Role-playing `dim_date`:** active relationship on `fact_purchase_item[receipt_date]`; inactive relationship on `order_date` activated via `USERELATIONSHIP()` when needed.
- **Snapshot & fan-out safety:** Closing inventory, AR, and stock-age measures use `LASTDATE` / as-of snapshot logic rather than summing across dates; procurement measures sum line-allocated fields (`base_amount`, `allocated_freight`, `allocated_handling`, `landed_cost_amount`), never repeated header columns (`total_receipt_amount`, `receipt_freight_total`).

---

## Technical Implementation Highlights

- **Perpetual Moving-Average Cost (MAC) Ledger:** Tracks chronological SKU unit cost on every inward receipt and outward dispatch with zero negative inventory balances.
- **Weight-Based Landed Cost Allocation & Penny Plugs:** Allocates truckload freight and dock handling proportionally across consignment lines, assigning exact rounding residuals so line sums tie to receipt headers with zero drift.
- **FIFO Remittance Allocation & Historical As-Of AR Replay:** Reconstructs open balances and overdue aging at any historical month-end by replaying payment allocations up to the selected snapshot date.
- **Independent 5-Sheet Excel Audit Model:** [`excel/Konkan_Kernel_Traders_Audit_Model.xlsx`](excel/Konkan_Kernel_Traders_Audit_Model.xlsx) independently cross-foots `Executive_Summary`, `MAC_Walk_Forward`, `Landed_Cost_Allocation`, `FIFO_Payment_Allocation`, and `As_Of_AR_Aging` using live formulas.
- **Controlled INR-to-Crore Presentation Migration (`PR #1`):** Added 9 separate numeric measures (`DIVIDE([Base], 10000000)`) in `_Measures` using custom format `₹ #,##0.00 "Cr"`, preserved all original base measures, re-pointed visual values/tooltips/sorts/Top N filters, set chart display units to `None` (`1D`), and verified zero `FORMAT()` text conversions and zero residual `₹M` scaling.
- **Export Precision Regression Fix:** [`scripts/export_powerbi_data.py`](scripts/export_powerbi_data.py) preserves two-decimal quantity precision (`915,694.48 kg`), guarded by `test_20_sales_quantity_precision`.

---

## Automated Testing & Data Quality

`tests/test_validation.py` contains **20 automated `pytest` assertions** covering schema integrity and accounting reconciliation:

- Referential integrity & primary-key / invoice-number uniqueness (`test_01`, `test_13`, `test_14`)
- Non-negative inventory & COGS (`test_02`, `test_17`)
- Monthly quantity & value ledger reconciliation (`test_03`, `test_04`)
- Freight/handling penny plugs & invoice math cross-foot (`test_05`, `test_06`)
- Tax-rule & GST exclusivity (`test_07`, `test_15`)
- MAC/COGS integrity, payment allocation & AR balance tie-out (`test_08`, `test_09`, `test_10`)
- Margin calibration, unmet demand logging, fill rate, payment dating, annual volume band, and CSV quantity precision (`test_11`, `test_12`, `test_16`, `test_18`, `test_19`, `test_20`)

Detailed governance and audit trails live in:
- [`docs/FINAL_QUALITY_AUDIT.md`](docs/FINAL_QUALITY_AUDIT.md)
- [`docs/INVENTORY_METHODOLOGY_AUDIT.md`](docs/INVENTORY_METHODOLOGY_AUDIT.md)
- [`docs/PROCUREMENT_METHODOLOGY_AUDIT.md`](docs/PROCUREMENT_METHODOLOGY_AUDIT.md)
- [`docs/POWER_BI_INVENTORY_IMPLEMENTATION.md`](docs/POWER_BI_INVENTORY_IMPLEMENTATION.md)

---

## Repository Directory Structure

```text
Cashew_Trade_Intelligence/
├── data/
│   ├── raw/                   # 15 deterministic raw CSVs (SEED = 42)
│   ├── clean/                 # 15 cleaned, normalized CSVs
│   ├── database/              # SQLite database (cashew_trade.db)
│   └── powerbi_export/        # 10 Gold star-schema CSVs for Power BI import
├── docs/
│   ├── PROJECT_BLUEPRINT.md
│   ├── DATA_DICTIONARY.md
│   ├── BUSINESS_RULES.md
│   ├── KPI_DEFINITIONS.md
│   ├── FINAL_QUALITY_AUDIT.md
│   ├── INVENTORY_METHODOLOGY_AUDIT.md
│   ├── POWER_BI_INVENTORY_IMPLEMENTATION.md
│   └── PROCUREMENT_METHODOLOGY_AUDIT.md
├── excel/
│   └── Konkan_Kernel_Traders_Audit_Model.xlsx
├── notebooks/
│   ├── 01_Data_Quality_and_Cleaning.ipynb
│   ├── 02_Exploratory_Data_Analysis.ipynb
│   └── 03_Sales_Procurement_and_Profitability_Analysis.ipynb
├── powerbi/
│   ├── Report.pbix                        # 5-page Power BI report (₹ Cr migration complete)
│   ├── dax_measures.dax                   # Audited DAX measure library
│   ├── model_documentation.md             # Star-schema topology & relationship matrix
│   ├── data_import_guide.md               # Gold CSV & Power Query import guide
│   ├── dashboard_design_specification.md
│   ├── dashboard_validation.md
│   ├── dashboard_wireframes.md
│   └── powerbi_implementation_checklist.md
├── reports/
│   ├── data_profiling_report.md
│   ├── phase2_kpi_report.md
│   └── stress_test_report.md              # See Limitations (conflicting summary figures)
├── scripts/
│   ├── build_notebooks.py
│   ├── compute_pbi_validation.py
│   ├── export_powerbi_data.py
│   └── inspect_star_schema.py
├── sql/
│   ├── 01_dimensions.sql
│   ├── 02_fact_views.sql
│   ├── 03_ar_views.sql
│   └── 04_kpi_queries.sql
├── src/
│   ├── config/                # Scenario parameters (parameters.py)
│   ├── generator/             # Entities, simulation, payments, stress test, pipeline
│   ├── cleaning/              # Normalization & cleaning logic
│   ├── database/              # schema.sql, loader.py, build_views.py
│   ├── excel/                 # build_audit_model.py
│   └── profiling/             # profiler.py
├── tests/
│   └── test_validation.py     # 20 automated pytest reconciliation checks
├── requirements.txt           # Core dependencies (pandas, numpy, pytest, openpyxl)
├── run_phase1.py              # Generate data, clean & load SQLite DB
├── run_phase2.py              # Build SQL views & KPI report
└── README.md
```

---

## Installation & Reproduction

### Prerequisites
- Python `3.10+` (verified on Python `3.14.5`, SQLite `3.50.4`)
- Git
- Microsoft Power BI Desktop (to inspect or refresh `powerbi/Report.pbix`)

### Core Pipeline Setup
```bash
# 1. Clone the repository
git clone https://github.com/kabirpatil12676/Cashew_Trade_Intelligence.git
cd Cashew_Trade_Intelligence

# 2. Install verified core dependencies (pandas, numpy, pytest, openpyxl)
pip install -r requirements.txt

# 3. Run Phase 1 — Generate synthetic data, clean CSVs & load SQLite database
python run_phase1.py

# 4. Run Phase 2 — Build SQL star-schema views & KPI report
python run_phase2.py

# 5. Export Gold CSVs for Power BI (preserving two-decimal quantity precision)
python scripts/export_powerbi_data.py

# 6. Build the independent 5-sheet Excel reconciliation workbook
python src/excel/build_audit_model.py

# 7. Run the automated reconciliation test suite (20/20 checks)
pytest tests/test_validation.py -v
```

### Viewing the Power BI Report
Open [`powerbi/Report.pbix`](powerbi/Report.pbix) directly in Microsoft Power BI Desktop. Scheduled refresh in the Power BI Service requires either an On-Premises Data Gateway or moving the local CSVs to cloud storage (OneDrive for Business / SharePoint Online).

### Optional: Re-running EDA Notebooks
The three executed `.ipynb` files are already committed with embedded outputs. `requirements.txt` covers only the core pipeline; regenerating notebooks via `python scripts/build_notebooks.py` additionally requires `nbformat`, `ipython`, `matplotlib`, and `seaborn`:

```bash
pip install nbformat ipython matplotlib seaborn
python scripts/build_notebooks.py
```

---

## Methodology, Assumptions & Limitations

- **100% Synthetic Dataset:** Every record is generated deterministically (`SEED = 42`). Figures model realistic wholesale patterns rather than actual trade data.
- **DSO Reconciliation Pending:** During audit, conflicting Days Sales Outstanding (DSO) formulas and historical values were identified across documentation and DAX (pre-discount `gross_amount + gst_amount` vs post-discount `net_taxable_amount + gst_amount`). Historical 2024/2025 DSO comparisons are intentionally omitted here pending formal reconciliation.
- **Stress-Test Report Discrepancy:** An isolated supply-shock scenario script exists (`src/generator/stress_test.py`), but [`reports/stress_test_report.md`](reports/stress_test_report.md) currently contains conflicting summary figures between its comparison table and narrative text. Those disputed figures are intentionally omitted pending regeneration/audit.
- **FIFO Stock-Ageing Coverage:** `fact_stock_age_monthly` contains **4 month-end snapshots (`2025-09-30` to `2025-12-31`)**; earlier periods correctly return `BLANK()`.
- **Grade-Level Matrix Currency:** On Page 3 of `powerbi/Report.pbix`, the **Grade-Level Commercial Performance** matrix intentionally retains detailed **INR** values while executive visuals display `₹ Cr`.
- **Minor Pre-Existing PBIX Precision/Hygiene Notes:** `fact_inventory_daily[inventory_value]` imports as whole-number Int64 (`+₹1.70` difference vs SQLite on `2025-12-31` closing valuation), three `TYPE=10` `₹ Cr` measures round stored values to 4 decimals (displaying identically at 2 decimals), and six `₹ Cr` format strings carry a leading space. These do not alter headline `₹ Cr` presentation.
- **Operational Scope Boundaries:** Single-warehouse hub (Kolhapur); static master-level supplier `quality_rating` (no per-GRN lab inspection scores); all 294 purchase receipts are marked `Paid` (zero payables delinquency modeled); **294 GRNs / 300 lines** reflect ~3.2 MT commercial truckloads rather than micro-lot line counts.

---

## Author

**Kabir Patil**
- **GitHub:** [kabirpatil12676/Cashew_Trade_Intelligence](https://github.com/kabirpatil12676/Cashew_Trade_Intelligence)
- **LinkedIn:** [LinkedIn](https://www.linkedin.com/in/kabir-patil-7a2a9b30f)
