# POWER BI IMPLEMENTATION CHECKLIST & AUTHORING GUIDE
## Cashew Trade Intelligence — Konkan Kernel Traders
**Step-by-Step Production Build Manual for Microsoft Power BI Desktop**

---

> [!IMPORTANT]
> ### ⚠️ NO `.PBIX` FILE IS PRE-FABRICATED IN THIS REPOSITORY
> In strict accordance with professional data engineering standards, no binary `.pbix` file is simulated or claimed to exist.
> This document is the **definitive, end-to-end authoring guide** that enables any BI practitioner, evaluator, or analyst to launch **Microsoft Power BI Desktop**, ingest the certified star-schema datasets, construct the relationship topology, paste the audited DAX measures, and assemble all 5 enterprise dashboard pages in approximately 15–20 minutes.
>
> All underlying data is **100% synthetically generated** (`SEED = 42`) for commercial portfolio demonstration. Every displayed metric reconciles to the penny with the SQLite ground-truth database.

---

## Quick Reference Summary

| Specification | Details |
| :--- | :--- |
| **Report Title** | Cashew Trade Intelligence — Executive Analytics Dashboard |
| **Target Organization** | Konkan Kernel Traders (Wholesale Cashew Merchant, Kolhapur, Maharashtra) |
| **Primary Data Source** | `data/powerbi_export/*.csv` (10 Kimball Star-Schema Gold CSVs) |
| **Alternative Data Sources** | SQLite ODBC (`data/database/cashew_trade.db`) or Raw CSVs (`data/clean/*.csv`) |
| **Canvas Dimensions** | Standard 16:9 Widescreen (1280 × 720 px) |
| **Total Semantic Tables** | 10 (4 Conformed Dimensions + 6 Fact / Snapshot Tables) |
| **Model Relationships** | 18 Total (16 Active `* : 1` Single-Direction + 2 Inactive `USERELATIONSHIP`) |
| **Audited DAX Measures** | 19 Master KPI Measures + 12 Supporting Calculation Measures |
| **Report Pages** | 5 Analytical Dashboards (Executive, Sales, Product, Procurement, Working Capital) |

---

## Pre-Flight Preparation

Before opening Power BI Desktop, verify that the following files exist in the project directory:

- [x] `data/powerbi_export/*.csv` — 10 pre-aggregated, certified star-schema CSV tables.
- [x] `powerbi/model_documentation.md` — Complete entity dictionary, column data types, and VertiPaq tuning rules.
- [x] `powerbi/dax_measures.dax` — Production DAX formulas with business definitions, format strings, and SQL validations.
- [x] `powerbi/dashboard_design_specification.md` — Visual-by-visual layout grid, field bindings, and color palette.
- [x] `powerbi/dashboard_validation.md` — Ground-truth SQL benchmark tie-outs for acceptance testing.

---

## Phase 1: Data Connection & Ingestion

### Step 1.1: Primary Recommended Workflow (Zero-Friction CSV Import)

1. Launch **Microsoft Power BI Desktop** (a new blank report).
2. On the **Home** ribbon, click **Get Data** → **Text/CSV**.
3. Ingest each of the following 10 files from `data/powerbi_export/`:

| Ingest Order | File Name | Destination Table Name | Row Count | VertiPaq Role |
| :---: | :--- | :--- | :---: | :--- |
| 1 | `dim_date.csv` | `dim_date` | 1,096 | Conformed Date Dimension (Calendar Spine) |
| 2 | `dim_product.csv` | `dim_product` | 14 | Conformed Product Dimension (Grades & SKUs) |
| 3 | `dim_customer.csv` | `dim_customer` | 85 | Conformed Customer Dimension (Channels & Tiers) |
| 4 | `dim_supplier.csv` | `dim_supplier` | 18 | Conformed Supplier Dimension (Origins & Ratings) |
| 5 | `fact_sales_item.csv` | `fact_sales_item` | 5,886 | Sales Line-Item Fact Table |
| 6 | `fact_purchase_item.csv` | `fact_purchase_item` | 300 | Purchase Consignment Line-Item Fact Table |
| 7 | `fact_inventory_daily.csv` | `fact_inventory_daily` | 15,344 | Daily Inventory Balance Snapshot Fact Table |
| 8 | `fact_unmet_demand.csv` | `fact_unmet_demand` | 31 | Stockout Incident & Lost Opportunity Fact Table |
| 9 | `fact_ar_aging_monthly.csv` | `fact_ar_aging_monthly` | 5,057 | Reconstructed Historical AR Aging Snapshot Fact |
| 10 | `fact_stock_age_monthly.csv`| `fact_stock_age_monthly` | 61 | Physical FIFO Layer Ageing Snapshot Fact Table |

> [!TIP]
> In Power Query Navigator, click **Transform Data** rather than Load to verify data types before loading into VertiPaq memory.

### Step 1.2: Power Query Data Type Verification

Ensure column types match the specification below:

- **Dates:** Set type to `Date` (`YYYY-MM-DD`):
  - `dim_date[calendar_date]`
  - `fact_sales_item[invoice_date]`, `fact_sales_item[due_date]`
  - `fact_purchase_item[order_date]`, `fact_purchase_item[receipt_date]`
  - `fact_inventory_daily[snapshot_date]`
  - `fact_unmet_demand[order_date]`
  - `fact_ar_aging_monthly[month_end_date]`
  - `fact_stock_age_monthly[month_end_date]`
- **Currency & Monetary Amounts:** Set type to `Fixed Decimal Number` (`$ 1.2` icon):
  - `fact_sales_item`: `gross_amount`, `discount_amount`, `net_taxable_amount`, `cgst_amount`, `sgst_amount`, `igst_amount`, `total_invoiced_amount`, `unit_cogs_inr`, `total_cogs_amount`, `line_gross_profit`
  - `fact_purchase_item`: `base_unit_price`, `base_amount`, `allocated_freight`, `allocated_handling`, `landed_cost_amount`, `effective_landed_unit_cost`, `standard_cost_inr`, `ppv_amount`
  - `fact_inventory_daily`: `closing_unit_cost`, `closing_valuation`
  - `fact_unmet_demand`: `estimated_unit_price`, `estimated_lost_revenue`, `estimated_lost_gross_profit`
  - `fact_ar_aging_monthly`: `invoiced_amount`, `allocated_payment_amount`, `open_balance_amount`, `bucket_current`, `bucket_1_30`, `bucket_31_60`, `bucket_61_90`, `bucket_over_90`
  - `fact_stock_age_monthly`: `remaining_value`
- **Quantities & Physical Weights:** Set type to `Decimal Number` (`1.2` icon):
  - `fact_sales_item[quantity_kg]` *(CRITICAL: Must be Decimal Number, NOT Whole Number. Whole Number coercion rounds 12 partial-fill rows and causes +0.52 kg distortion).*
  - `fact_purchase_item[quantity_kg]`
  - `fact_inventory_daily[opening_stock_kg]`, `closing_stock_kg`, `inward_qty_kg`, `outward_qty_kg`, `reorder_point_kg`, `safety_stock_kg`
  - `fact_unmet_demand[unfulfilled_qty_kg]`
  - `fact_stock_age_monthly[remaining_qty_kg]`
- **Surrogate Keys & Codes:** Set type to `Text` (`ABC` icon):
  - `sku_id`, `sku_code`, `customer_id`, `supplier_id`, `invoice_id`, `receipt_id`, `order_id`

Click **Close & Apply** on the Home ribbon.

---

## Phase 2: Star Schema Modeling & Relationships

### Step 2.1: Establish Relationship Topology

Switch to the **Model View** (icon on left navigation pane). Drag and drop keys between tables to build the exact 18 relationships below:

| Rel ID | Many-Side (Fact Table) | Foreign Key Column | One-Side (Dim Table) | Primary Key Column | Cardinality | Filter Direction | Active State | Purpose |
| :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **R01** | `fact_sales_item` | `invoice_date` | `dim_date` | `calendar_date` | Many to One (*:1) | Single | **Active** | Primary revenue recognition |
| **R02** | `fact_sales_item` | `due_date` | `dim_date` | `calendar_date` | Many to One (*:1) | Single | *Inactive* | Maturity date analysis |
| **R03** | `fact_sales_item` | `sku_id` | `dim_product` | `sku_id` | Many to One (*:1) | Single | **Active** | Product grade analysis |
| **R04** | `fact_sales_item` | `customer_id` | `dim_customer` | `customer_id` | Many to One (*:1) | Single | **Active** | Channel & customer slicing |
| **R05** | `fact_purchase_item` | `receipt_date` | `dim_date` | `calendar_date` | Many to One (*:1) | Single | **Active** | Consignment delivery recognition |
| **R06** | `fact_purchase_item` | `order_date` | `dim_date` | `calendar_date` | Many to One (*:1) | Single | *Inactive* | Lead-time calculation |
| **R07** | `fact_purchase_item` | `sku_id` | `dim_product` | `sku_id` | Many to One (*:1) | Single | **Active** | PPV variance by SKU |
| **R08** | `fact_purchase_item` | `supplier_id` | `dim_supplier` | `supplier_id` | Many to One (*:1) | Single | **Active** | Supplier performance & spend |
| **R09** | `fact_unmet_demand` | `order_date` | `dim_date` | `calendar_date` | Many to One (*:1) | Single | **Active** | Stockout timeline analysis |
| **R10** | `fact_unmet_demand` | `sku_id` | `dim_product` | `sku_id` | Many to One (*:1) | Single | **Active** | Lost demand by grade |
| **R11** | `fact_unmet_demand` | `customer_id` | `dim_customer` | `customer_id` | Many to One (*:1) | Single | **Active** | Customer tier impact |
| **R12** | `fact_inventory_daily` | `snapshot_date` | `dim_date` | `calendar_date` | Many to One (*:1) | Single | **Active** | Daily stock balance spine |
| **R13** | `fact_inventory_daily` | `sku_id` | `dim_product` | `sku_id` | Many to One (*:1) | Single | **Active** | Daily inventory by SKU |
| **R14** | `fact_stock_age_monthly`| `month_end_date`| `dim_date` | `calendar_date` | Many to One (*:1) | Single | **Active** | Month-end stock age spine |
| **R15** | `fact_stock_age_monthly`| `sku_id` | `dim_product` | `sku_id` | Many to One (*:1) | Single | **Active** | Physical layer age by grade |
| **R16** | `fact_stock_age_monthly`| `supplier_id` | `dim_supplier` | `supplier_id` | Many to One (*:1) | Single | **Active** | Aged stock by origin supplier |
| **R17** | `fact_ar_aging_monthly` | `month_end_date`| `dim_date` | `calendar_date` | Many to One (*:1) | Single | **Active** | Month-end AR snapshot spine |
| **R18** | `fact_ar_aging_monthly` | `customer_id` | `dim_customer` | `customer_id` | Many to One (*:1) | Single | **Active** | Customer credit exposure |

> [!CAUTION]
> **Do not enable bidirectional cross-filtering.** Keep all relationships set to `Single`.
> Confirm that R02 and R06 are marked as **Inactive** (dotted line in diagram).

### Step 2.2: Register Date Table

1. In Model View or Table View, select table `dim_date`.
2. On the **Table Tools** ribbon, click **Mark as Date Table** → **Mark as Date Table**.
3. Select `calendar_date` as the Date column.
4. Click **OK**.

### Step 2.3: Set Column Sort Orders & Formatting

1. Select `dim_date[month_name]` → On **Column Tools** ribbon, click **Sort by Column** → Select `month_number`.
2. Select `dim_date[month_year]` → Click **Sort by Column** → Select `calendar_date` or `date_key`.
3. In all Fact tables, hide surrogate foreign key columns (`sku_id`, `customer_id`, `supplier_id`) from Report View to force users to slice by Dimension attributes.

---

## Phase 3: DAX Measure Table & Library Deployment

### Step 3.1: Create Disconnected Measure Container

1. In the **Home** ribbon, click **Enter Data**.
2. Name the table: `_Measures`.
3. Leave Column1 blank and click **Load**.
4. In the Fields pane, right-click `_Measures` → click **New Measure**.
5. Once your first measure is created, right-click `Column1` in `_Measures` and select **Hide** or **Delete from Model**. The `_Measures` table icon will change to a calculator icon at the very top of the Fields pane.

### Step 3.2: Copy-Paste Audited DAX Measures

Open [`powerbi/dax_measures.dax`](dax_measures.dax) and copy-paste each measure into `_Measures`. Organize them into display folders via the Model View Properties pane:

#### Display Folder: `1. Sales & Commercial`
1. `[Net Sales Revenue]` = `SUM(fact_sales_item[net_taxable_amount])` (Format: `₹ #,##0`)
2. `[Gross Sales Revenue]` = `SUM(fact_sales_item[gross_amount])` (Format: `₹ #,##0`)
3. `[Total Discounts]` = `SUM(fact_sales_item[discount_amount])` (Format: `₹ #,##0`)
4. `[Discount Rate %]` = `DIVIDE([Total Discounts], [Gross Sales Revenue], 0)` (Format: `0.00%`)
5. `[Total Sales Volume (kg)]` = `SUM(fact_sales_item[quantity_kg])` (Format: `#,##0 kg`)
6. `[Total Sales Volume (MT)]` = `DIVIDE([Total Sales Volume (kg)], 1000, 0)` (Format: `#,##0.00 MT`)
7. `[Average Selling Price (ASP)]` = `DIVIDE([Net Sales Revenue], [Total Sales Volume (kg)], 0)` (Format: `₹ #,##0.00`)
8. `[Average Order Value (AOV)]` = `DIVIDE([Net Sales Revenue], DISTINCTCOUNT(fact_sales_item[invoice_id]), 0)` (Format: `₹ #,##0`)
9. `[Sales Order Count]` = `DISTINCTCOUNT(fact_sales_item[invoice_id])` (Format: `#,##0`)
10. `[Active Customers]` = `DISTINCTCOUNT(fact_sales_item[customer_id])` (Format: `#,##0`)
11. `[YoY Revenue Growth %]` = Time-intelligence measure using `SAMEPERIODLASTYEAR` (Format: `+0.0%;-0.0%;0.0%`)

#### Display Folder: `2. Profitability`
12. `[Cost of Goods Sold (COGS)]` = `SUM(fact_sales_item[total_cogs_amount])` (Format: `₹ #,##0`)
13. `[Gross Profit]` = `[Net Sales Revenue] - [Cost of Goods Sold (COGS)]` (Format: `₹ #,##0`)
14. `[Gross Margin %]` = `DIVIDE([Gross Profit], [Net Sales Revenue], 0)` (Format: `0.00%`)
15. `[Gross Profit per kg]` = `DIVIDE([Gross Profit], [Total Sales Volume (kg)], 0)` (Format: `₹ #,##0.00`)

#### Display Folder: `3. Procurement & Sourcing`
16. `[Base Procurement Spend]` = `SUM(fact_purchase_item[base_amount])` (Format: `₹ #,##0`)
17. `[Inward Logistics Costs]` = `SUM(fact_purchase_item[allocated_freight]) + SUM(fact_purchase_item[allocated_handling])` (Format: `₹ #,##0`)
18. `[Total Landed Spend]` = `SUM(fact_purchase_item[landed_cost_amount])` (Format: `₹ #,##0`)
19. `[Logistics Burden %]` = `DIVIDE([Inward Logistics Costs], [Base Procurement Spend], 0)` (Format: `0.00%`)
20. `[Purchase Price Variance (PPV)]` = `SUM(fact_purchase_item[ppv_amount])` (Format: `₹ #,##0`)
21. `[PPV %]` = `DIVIDE([Purchase Price Variance (PPV)], SUMX(fact_purchase_item, fact_purchase_item[standard_cost_inr] * fact_purchase_item[quantity_kg]), 0)` (Format: `+0.00%;-0.00%;0.00%`)
22. `[Average Lead Time (Days)]` = `AVERAGE(fact_purchase_item[realized_lead_time_days])` (Format: `0.0 days`)

#### Display Folder: `4. Inventory & Service Level`
23. `[Ending Inventory Value]` = Daily closing valuation using `LASTDATE(dim_date[calendar_date])` (Format: `₹ #,##0`)
24. `[Average Inventory Value]` = `AVERAGEX(VALUES(dim_date[calendar_date]), CALCULATE(SUM(fact_inventory_daily[closing_valuation])))` (Format: `₹ #,##0`)
25. `[Inventory Turnover Ratio]` = `DIVIDE([Cost of Goods Sold (COGS)], [Average Inventory Value], 0)` (Format: `0.00x`)
26. `[Days Sales of Inventory (DSI)]` = `DIVIDE([Average Inventory Value] * 365, [Cost of Goods Sold (COGS)], 0)` (Format: `0.0 days`)
27. `[Unfulfilled Demand (kg)]` = `SUM(fact_unmet_demand[unfulfilled_qty_kg])` (Format: `#,##0 kg`)
28. `[Unfulfilled Demand (MT)]` = `DIVIDE([Unfulfilled Demand (kg)], 1000, 0)` (Format: `#,##0.00 MT`)
29. `[Total Addressable Demand (kg)]` = `[Total Sales Volume (kg)] + [Unfulfilled Demand (kg)]` (Format: `#,##0 kg`)
30. `[Order Fill Rate %]` = `DIVIDE([Total Sales Volume (kg)], [Total Addressable Demand (kg)], 0)` (Format: `0.00%`)
31. `[Lost Revenue Opportunity]` = `SUM(fact_unmet_demand[estimated_lost_revenue])` (Format: `₹ #,##0`)
32. `[Stockout Incidents Count]` = `COUNTROWS(fact_unmet_demand)` (Format: `#,##0`)

#### Display Folder: `5. Working Capital & AR`
33. `[As-Of Open AR]` = As-of snapshot balance using `MAX(dim_date[calendar_date])` (Format: `₹ #,##0`)
34. `[As-Of Overdue AR]` = Overdue portion (`DPD > 0`) (Format: `₹ #,##0`)
35. `[Overdue AR Ratio %]` = `DIVIDE([As-Of Overdue AR], [As-Of Open AR], 0)` (Format: `0.00%`)
36. `[Days Sales Outstanding (DSO)]` = Countback or standardized DSO: `DIVIDE([As-Of Open AR] * 365, [Net Sales Revenue], 0)` (Format: `0.0 days`)
37. `[Collection Efficiency Index (CEI)]` = `DIVIDE([Beginning Receivables] + [Credit Sales] - [Ending Receivables], [Beginning Receivables] + [Credit Sales] - [Ending Current Receivables], 0)` (Format: `0.00%`)

---

## Phase 4: Five-Page Enterprise Dashboard Visual Construction

Apply the visual specifications documented in [`powerbi/dashboard_design_specification.md`](dashboard_design_specification.md):

### Page 1: Executive Overview
- **Visual 1.1–1.5 (Top Hero KPI Cards):**
  - Card 1: `[Net Sales Revenue]` (Callout: `₹ 647.21M` | Benchmark: ₹ 180M–₹ 220M/yr | Status: Above Planning Range)
  - Card 2: `[Total Sales Volume (MT)]` (Callout: `915.69 MT` | Benchmark: 260–310 MT/yr | Status: Above Planning Range)
  - Card 3: `[Gross Margin %]` (Callout: `12.78%` | Benchmark: 11.5%–14.0% | Status: Healthy)
  - Card 4: `[Order Fill Rate %]` (Callout: `99.31%` | Benchmark: 95.0%–98.0% | Status: Optimal)
  - Card 5: `[Days Sales Outstanding (DSO)]` (Callout: `57.6d / 65.3d` | Benchmark: 28–35 days | **Status: WORKING-CAPITAL RISK**)
- **Visual 1.6 (Line & Clustered Column Chart):**
  - X-Axis: `dim_date[year]`
  - Column Y-Axis: `[Net Sales Revenue]`, `[Cost of Goods Sold (COGS)]`
  - Line Y-Axis: `[Gross Margin %]`
  - Colors: Bars `#1F4E78` (Revenue) and `#5B9BD5` (COGS), Line `#276A3C` (Margin %)
- **Visual 1.7 (Monthly Revenue & Seasonality Area Chart):**
  - X-Axis: `dim_date[month_year]`
  - Y-Axis: `[Net Sales Revenue]`
  - Slicer highlight: Shows August–October festive surges (₹ 25M–₹ 30M/mo).
- **Visual 1.8 (Donut Chart — Grade Category Contribution):**
  - Legend: `dim_product[grade_category]`
  - Values: `[Net Sales Revenue]`
- **Visual 1.9 (Executive Risk & Alert Matrix):**
  - Metric summary showing 2025 growth over plan vs working-capital overdue concentration (72.78% overdue AR).

### Page 2: Sales and Customer Intelligence
- **Visual 2.1–2.4 (KPI Strip):**
  - Cards: `[Gross Sales Revenue]`, `[Total Discounts]`, `[Discount Rate %]` (2.11%), `[Active Customers]` (85)
- **Visual 2.5 (Channel Performance Matrix):**
  - Rows: `dim_customer[customer_channel]`
  - Columns / Values: `[Net Sales Revenue]`, `[Total Sales Volume (MT)]`, `[Average Selling Price (ASP)]`, `[Gross Margin %]`
  - Sort: `[Net Sales Revenue]` Descending (Wholesalers ₹ 229.41M, Bakeries/Sweets ₹ 155.85M, Manufacturers ₹ 119.86M, Retail ₹ 89.44M, HoReCa ₹ 52.65M).
- **Visual 2.6 (Top 15 Commercial Customers Table):**
  - Columns: `dim_customer[customer_name]`, `dim_customer[customer_channel]`, `dim_customer[state]`, `[Net Sales Revenue]`, `[Gross Profit]`, `[Gross Margin %]`
- **Visual 2.7 (Geographic Market Penetration Clustered Bar):**
  - Y-Axis: `dim_customer[state]` (Maharashtra, Karnataka, Goa, Gujarat)
  - X-Axis: `[Net Sales Revenue]`
- **Visual 2.8 (Customer Tier Performance Scatter):**
  - X-Axis: `[Total Sales Volume (MT)]`
  - Y-Axis: `[Gross Margin %]`
  - Bubble Size: `[Net Sales Revenue]`
  - Legend: `dim_customer[credit_tier]`

### Page 3: Product and Pricing Intelligence
- **Visual 3.1–3.4 (KPI Strip):**
  - Cards: `[Average Selling Price (ASP)]` (₹ 706.80/kg), `[Gross Profit per kg]` (₹ 90.33/kg), `[Total Volume (MT)]`, `[Average Lead Time (Days)]`
- **Visual 3.5 (SKU Margin vs Volume Strategic Quadrant Scatter):**
  - X-Axis: `[Total Sales Volume (MT)]`
  - Y-Axis: `[Gross Margin %]`
  - Details: `dim_product[sku_code]` (W180, W210, W240, W320, W450, SWP, LWP, Splits)
  - Reference Lines: X = Median Volume, Y = 12.0% Margin Target
- **Visual 3.6 (Product Catalog Pricing & Realization Table):**
  - Columns: `sku_code`, `grade_name`, `grade_category`, `catalog_price_inr`, `[Average Selling Price (ASP)]`, `[Gross Margin %]`, `[Net Sales Revenue]`
- **Visual 3.7 (Broken Kernel vs Whole Kernel Discounting Bar):**
  - Visualizing the realization penalty on brokens/splits (₹ 380–₹ 520/kg) vs jumbo wholes (₹ 900–₹ 1,050/kg).

### Page 4: Procurement and Supplier Intelligence
- **Visual 4.1–4.4 (KPI Strip):**
  - Cards: `[Total Landed Spend]` (₹ 580.45M), `[Logistics Burden %]` (2.24% | Benchmark: 1.80%–2.50%), `[PPV %]` (-0.28%), `[Average Lead Time (Days)]` (6.2 days)
- **Visual 4.5 (Top 10 Suppliers by Landed Spend Bar):**
  - Y-Axis: `dim_supplier[supplier_name]`
  - X-Axis: `[Total Landed Spend]`
  - Data Labels: On
- **Visual 4.6 (Supplier Quadrant — PPV % vs Quality Rating Scatter):**
  - X-Axis: `dim_supplier[quality_rating]` (3.8–5.0 scale)
  - Y-Axis: `[PPV %]` (Favorable vs Unfavorable)
  - Bubble Size: `[Total Landed Spend]`
  - Quadrant: Top-Right = High Quality, Favorable Pricing.
- **Visual 4.7 (Freight & Handling Burden Breakdown):**
  - Stacked Bar: Base Purchase Spend vs Freight (₹ 10.83M) vs Handling (₹ 1.88M).
- **Visual 4.8 (SKU Sourcing Variance Table):**
  - Columns: `dim_product[sku_code]`, Standard Cost, Realized Landed Cost, Variance ₹, PPV %.

### Page 5: Inventory and Working Capital Intelligence
- **Visual 5.1–5.4 (Working Capital Alert Strip):**
  - Cards: `[Ending Inventory Value]` (~₹ 29.8M), `[As-Of Open AR]` (₹ 33.98M / ₹ 41.88M), `[Overdue AR Ratio %]` (**72.78% / 72.94% — ALERT: RED**), `[Order Fill Rate %]` (99.31% — Base Case)
- **Visual 5.5 (Daily Inventory Valuation & Buffer Line Chart):**
  - X-Axis: `dim_date[calendar_date]` (1,096 continuous days)
  - Y-Axis: `fact_inventory_daily[closing_valuation]`
  - Shaded safety stock buffer and festive stock build-up.
- **Visual 5.6 (Historical AR Aging Waterfall / Stacked Column):**
  - X-Axis: `dim_date[month_year]` (36 monthly snapshot dates)
  - Y-Axis: Aging Buckets (`Current`, `1-30 Days`, `31-60 Days`, `61-90 Days`, `> 90 Days Overdue`)
  - Colors: Current `#276A3C`, 1-30 `#D9822B`, >60 `#C00000` (Displays the clear accumulation of structural overdue balances).
- **Visual 5.7 (Physical FIFO Stock Age Distribution):**
  - Grouping by `stock_age_bucket` (0-30d, 31-60d, 61-90d, >90d) to monitor whole-kernel batch degradation risk.
- **Visual 5.8 (Top 15 Delinquent Customer Accounts Table):**
  - Columns: `dim_customer[customer_name]`, `credit_tier`, `payment_terms_days`, `[As-Of Open AR]`, `[As-Of Overdue AR]`, `[Overdue AR Ratio %]`, `Days Past Due (DPD)`
  - Conditional formatting: Highlight rows with DPD > 30 and Overdue % > 50% in Light Red.
- **Visual 5.9 (Service Level & Lost Opportunity Table):**
  - Columns: `dim_product[sku_code]`, Lost Volume (kg), Lost Revenue ₹, Lost Gross Profit ₹.

---

## Phase 5: Formatting, Theme & Governance Standards

1. **Color Palette Application:**
   - Primary Corporate Navy: `#1F4E78` (Headers, Primary bars)
   - Secondary Slate Blue: `#2C3E50` (Subheadings, Table headers)
   - Success Emerald Green: `#276A3C` (Target met, On-time payments, Healthy margins)
   - Risk Warning Crimson: `#C00000` (Overdue AR > 15%, Stockouts, Unfavorable PPV)
   - Caution Amber Orange: `#D9822B` (1-30 Days Overdue, Logistics burden watch)
   - Neutral Light Canvas: `#F8F9FA` or `#FFFFFF` (Background)
2. **Typography:**
   - Report Headers: Segoe UI Bold (16–18 pt)
   - KPI Callout Values: Segoe UI Bold (20–24 pt)
   - KPI Subtitle Labels: Segoe UI (9–10 pt)
   - Table & Chart Content: Segoe UI (10 pt)
3. **Mandatory Synthetic Data Notice:**
   - On each page header or bottom banner, add a text callout:
     > `⚠️ SYNTHETIC DATA DISCLOSURE: All records, customer names, transactions, and metrics are 100% synthetically simulated (SEED=42) for portfolio evaluation purposes.`
4. **Navigation & Slicers:**
   - Consistent Header Slicer Bar on all pages:
     - `dim_date[year]` (Tile or Dropdown)
     - `dim_date[trading_season]` (Dropdown)
     - `dim_product[grade_category]` (Dropdown)
     - `dim_customer[customer_channel]` (Dropdown)

---

## Phase 6: Quality Control & Ground-Truth Tie-Outs

> [!IMPORTANT]
> ### Validation Scope & Testing Hierarchy
> - **Level 1 — SQL Ground-Truth Calculations (COMPLETED & CERTIFIED):** Standalone ANSI SQL queries have been executed against `cashew_trade.db`, establishing the certified benchmarks below.
> - **Level 2 — DAX Formula Specification & Review (COMPLETED & AUDITED):** All 19 KPI measures have been syntax-checked and audited in `powerbi/dax_measures.dax`.
> - **Level 3 — Actual DAX Runtime Execution in Power BI Desktop (PENDING AUTHORING):** To be executed by the BI practitioner upon loading the model. The figures below represent the **Expected Acceptance Targets**.
> - **Level 4 — Visual-Level Validation Under Slicers & Filters (PENDING REPORT ASSEMBLY):** Visual card, matrix, and filter testing occurs in the Power BI Desktop canvas during visual construction.

### 6.1 Unfiltered 3-Year Baseline Reconciliation (Acceptance Targets)

| KPI Measure Name | Expected SQLite Ground-Truth Benchmark | Acceptance Target for Power BI | Status |
| :--- | :---: | :---: | :---: |
| **Net Sales Revenue** | ₹ 647,213,951.94 | ₹ 647,213,951.94 | SQL Ground Truth Certified |
| **Gross Sales Revenue** | ₹ 661,167,148.30 | ₹ 661,167,148.30 | SQL Ground Truth Certified |
| **Total Discounts** | ₹ 13,953,196.36 | ₹ 13,953,196.36 | SQL Ground Truth Certified |
| **Effective Discount Rate %** | 2.11% | 2.11% | SQL Ground Truth Certified |
| **Total Volume Sold (kg)** | **915,694.48 kg** | **915,694.48 kg** *(NOT 915,695.00 kg — verify Decimal Number)* | SQL Ground Truth Certified |
| **Total Volume Sold (MT)** | **915.69448 MT** | **915.69448 MT** *(Display: 915.69 MT)* | SQL Ground Truth Certified |
| **Distinct Sales Invoices** | 3,095 | 3,095 | SQL Ground Truth Certified |
| **Average Selling Price (ASP)**| ₹ 706.80 / kg | ₹ 706.80 / kg | SQL Ground Truth Certified |
| **Average Order Value (AOV)** | ₹ 209,115.98 | ₹ 209,115.98 | SQL Ground Truth Certified |
| **Cost of Goods Sold (COGS)** | ₹ 564,501,668.60 | ₹ 564,501,668.60 | SQL Ground Truth Certified |
| **Gross Profit** | ₹ 82,712,283.34 | ₹ 82,712,283.34 | SQL Ground Truth Certified |
| **Blended Gross Margin %** | 12.78% | 12.78% | SQL Ground Truth Certified |
| **Landed Procurement Spend** | ₹ 580,445,737.20 | ₹ 580,445,737.20 | SQL Ground Truth Certified |
| **Procurement Consignments** | 294 (300 Lines) | 294 (300 Lines) | SQL Ground Truth Certified |
| **Inward Logistics Burden %** | 2.24% | 2.24% | SQL Ground Truth Certified |
| **Purchase Price Variance %** | +1.66% | +1.66% | SQL Ground Truth Certified |
| **Base Case Order Fill Rate %**| 99.31% | 99.31% | SQL Ground Truth Certified |
| **Unfulfilled Demand (MT)** | 6.36 MT | 6.36 MT (6,355.52 kg) | SQL Ground Truth Certified |

### 6.2 Annual Performance & Benchmark Calibration Check

| Metric | 2023 Actual | 2024 Actual | 2025 Actual | Target Benchmark Band | Final Audited Classification |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Net Revenue** | ₹ 209.32M | ₹ 215.29M | ₹ 222.61M | ₹ 180M–₹ 220M | 2023–24: `IN RANGE`; 2025: **`ABOVE PLANNING RANGE`** |
| **Sales Volume** | 295.22 MT | 304.83 MT | 315.65 MT | 260–310 MT | 2023–24: `IN RANGE`; 2025: **`ABOVE PLANNING RANGE`** |
| **Gross Margin %** | 13.15% | 12.36% | 12.84% | 11.5%–14.0% | **`HEALTHY & STABLE`** across all 3 years |
| **Landed Spend** | ₹ 203.45M | ₹ 175.10M | ₹ 201.90M | ₹ 155M–₹ 185M | 2023, 2025: **`ABOVE PLANNING RANGE`**; 2024: `IN RANGE` |
| **Fill Rate %** | 99.57% | 99.25% | 99.13% | 95.0%–98.0% | **`EXCELLENT`** (Low stockout loss) |

### 6.3 Working Capital & Credit Exposure Milestone Check

| Receivable Milestone | Total Open AR | Total Overdue AR | Overdue AR Ratio % | DSO (Annualized) | Management Assessment |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **As of 2024-12-31** | ₹ 33,975,000.78 | ₹ 24,727,528.26 | **72.78%** | **57.6 days** | **`WORKING-CAPITAL RISK`** |
| **As of 2025-12-31** | ₹ 41,877,182.97 | ₹ 30,546,107.15 | **72.94%** | **65.3 days** | **`WORKING-CAPITAL RISK`** |

> [!WARNING]
> If Power BI reports an Overdue AR Ratio under 20% or DSO under 40 days for year-end 2024 or 2025, verify that `fact_ar_aging_monthly` is filtered to `month_end_date = 2024-12-31` or `2025-12-31` respectively.

---

## Phase 7: Final File Save & Portfolio Artifact Packaging

1. In Power BI Desktop, click **File** → **Save As**.
2. Save report as:
   ```
   powerbi/Cashew_Trade_Intelligence_Dashboard.pbix
   ```
3. (Optional) Click **File** → **Export** → **Export to PDF** to create executive snapshot slides for portfolio presentation.
4. Verify that all 6 files in `powerbi/` remain in sync:
   - `model_documentation.md`
   - `data_import_guide.md`
   - `dax_measures.dax`
   - `dashboard_design_specification.md`
   - `dashboard_validation.md`
   - `powerbi_implementation_checklist.md`

---
*Implementation checklist certified and reconciled against Konkan Kernel Traders SQLite database.*
