# POWER BI DASHBOARD DESIGN SPECIFICATION
## Cashew Trade Intelligence — Konkan Kernel Traders
**Production 5-Page Executive Reporting Suite Specification & Visual Bindings**

---

> [!IMPORTANT]
> ### ⚠️ SYNTHETIC DATA GOVERNANCE DISCLAIMER
> All visualizations, cards, charts, and tables in this dashboard display **100% synthetically generated** data (`SEED = 42`).
> Every report page must visibly display the synthetic data disclosure badge in the header.

---

## 1. Global Report Styling & Theme Standards

| Parameter | Standard Value | Description |
| :--- | :--- | :--- |
| **Canvas Dimensions** | 16:9 Standard (`1280 × 720 px` or `1920 × 1080 px`) | Optimized for enterprise desktop display & web service viewing |
| **Primary Theme Color** | Deep Navy Blue (`#1F4E78`) | Visual headers, primary bars, active navigation buttons |
| **Secondary Accent** | Dark Slate (`#2C3E50`) | Volume series, secondary cards, neutral highlights |
| **Profit / Target Color** | Emerald Forest Green (`#276A3C`) | Gross profit, margin bars, compliant service levels |
| **Alert / Risk Color** | Crimson Red (`#C00000`) | Working-capital risk, overdue debt, stockout incidents |
| **Growth / Warning Color**| Amber Gold (`#D9822B`) | Above planning range indicators, trade discounts, review flags |
| **Canvas Background** | Pure White (`#FFFFFF`) / Off-White (`#F8F9FA`)| Clean, professional enterprise report presentation |
| **Card Fill Color** | Soft Ice Blue (`#F0F4F8`) | Subtle card contrast with 1px border (`#D9E1F2`) |
| **Font Family** | `Segoe UI` (Primary) / `Segoe UI Semibold` (Headers)| Microsoft Power BI native enterprise typography |

### Global Header Bar (Present on all 5 Pages):
- **Title Block:** `KONKAN KERNEL TRADERS | Wholesale Cashew Business Intelligence` (Font: 14pt Semibold Navy)
- **Page Breadcrumb:** Current Page Name (e.g., `Executive Overview`, `Sales & Customer Intelligence`)
- **Top Slicers:** `Calendar Year` (Tile/Button Slicer: `All`, `2023`, `2024`, `2025`), `Trading Season` (Dropdown)
- **Mandatory Badge:** `⚠️ SYNTHETIC DATA (SEED=42) — FOR PORTFOLIO DEMONSTRATION ONLY` (Font: 9pt Italic Slate)

---

## 2. Page 1: Executive Overview & Commercial Scorecard

### 2.1 Page Objective & Business Purpose
Provides the Chief Executive Officer (CEO) and Chief Financial Officer (CFO) with an immediate, high-impact assessment of commercial revenue health, physical volume throughput, realized gross margin, working-capital liquidity, and customer fulfillment performance.

### 2.2 Visual Layout & Grid Coordinate Map
```
+---------------------------------------------------------------------------------------------------+
| GLOBAL HEADER BAR: Title | Slicers: [Year: All | 2023 | 2024 | 2025] [Season: All] | Synthetic Badge |
+---------------------------------------------------------------------------------------------------+
| [Card 1: Net Rev] | [Card 2: Vol MT] | [Card 3: GM %] | [Card 4: Fill Rate] | [Card 5: DSO Risk]   |
+-------------------------------------------+-------------------------------------------------------+
| Visual 1.1: 3-Year Commercial P&L Trend   | Visual 1.2: Annual Volume vs Planning Range           |
| (Line & Clustered Column: Revenue & GM%)  | (Clustered Bar with 260-310 MT Planning Target Band)  |
+-------------------------------------------+-------------------------------------------------------+
| Visual 1.3: Revenue by Trade Channel      | Visual 1.4: Working Capital & Credit Risk Summary     |
| (Donut Chart with Profit Contribution)    | (Decomposition Tree: Total Debt -> Channel -> Tier)   |
+---------------------------------------------------------------------------------------------------+
```

### 2.3 Detailed Visual Specifications

#### Top KPI Cards (Row 1):
1. **Card 1.01: Net Sales Revenue (ex-GST)**
   - *DAX Measure:* `[Net Sales Revenue]`
   - *Display Value:* `₹ 647.21M` (Unfiltered) / `₹ 215.29M` (2024) / `₹ 222.61M` (2025)
   - *Formatting:* Currency, In Millions (`₹#,##0.00 M`).
   - *Sub-Label / Callout:* `ℹ️ 2025 Above Planning Range (+1.2%)`
2. **Card 1.02: Total Volume Sold**
   - *DAX Measure:* `[Total Volume Sold (MT)]`
   - *Display Value:* `915.69 MT` (Unfiltered) / `304.83 MT` (2024) / `315.65 MT` (2025)
   - *Formatting:* Decimal (`#,##0.0 MT`).
   - *Sub-Label / Callout:* `ℹ️ 2025 Above Planning Range (+1.8%)`
3. **Card 1.03: Blended Gross Margin %**
   - *DAX Measure:* `[Gross Margin %]`
   - *Display Value:* `12.78%` (Unfiltered) / `12.36%` (2024) / `12.84%` (2025)
   - *Formatting:* Percentage (`0.00%`).
   - *Color Indicator:* Green (`#276A3C`) — within 12.50%–14.50% target band.
4. **Card 1.04: Order Fill Rate % (Base Case)**
   - *DAX Measure:* `[Order Fill Rate %]`
   - *Display Value:* `99.31%`
   - *Formatting:* Percentage (`0.00%`).
   - *Sub-Label / Callout:* `✅ Target Met (Only 6.36 MT Unmet)`
5. **Card 1.05: Days Sales Outstanding (DSO)**
   - *DAX Measure:* `[Days Sales Outstanding (DSO)]`
   - *Display Value:* `57.6 Days` (2024-12-31) / `65.3 Days` (2025-12-31)
   - *Formatting:* Decimal (`0.0 Days`).
   - *Color Indicator:* Crimson Red (`#C00000`) — `⚠️ WORKING-CAPITAL RISK (Target: 28-35d)`.

#### Analytical Visuals (Rows 2 & 3):
- **Visual 1.1: 3-Year Commercial P&L Performance & Gross Margin Band**
  - *Visual Type:* Line and Clustered Column Chart.
  - *X-Axis:* `dim_date[year]` (or `dim_date[month_year]` when drilled down).
  - *Column Y-Axis:* `[Net Sales Revenue]` (Columns: Navy Blue `#1F4E78`).
  - *Line Y-Axis:* `[Gross Margin %]` (Line: Crimson Red `#C00000`, 3px stroke with circular markers).
  - *Reference Lines:* Constant lines at `12.50%` and `14.50%` (Shaded Target Corridor: Green `#E2EFDA`).
  - *Decision Enabled:* Verifies whether top-line volume growth dilutes unit gross profitability.
- **Visual 1.2: Annual Sales Tonnage vs Planning Benchmark**
  - *Visual Type:* Clustered Bar Chart.
  - *Y-Axis:* `dim_date[year]`.
  - *X-Axis:* `[Total Volume Sold (MT)]`.
  - *Reference Band:* Lower bound `260 MT`, Upper bound `310 MT`.
  - *Data Labels:* `295.2 MT` (2023), `304.8 MT` (2024), `315.6 MT` (2025).
  - *Decision Enabled:* Highlights 2025 tonnage exceeding the planning ceiling by 5.65 MT (+1.8%).
- **Visual 1.3: Revenue & Profit Contribution by Customer Channel**
  - *Visual Type:* Donut Chart.
  - *Legend:* `dim_customer[customer_channel]`.
  - *Values:* `[Net Sales Revenue]`.
  - *Tooltip Fields:* `[Total Volume Sold (MT)]`, `[Gross Profit Amount]`, `[Gross Margin %]`.
  - *Key Distribution:* Wholesale Stockists (42.1%), Sweet Chains (35.7%), Modern Retail (7.7%), Food Processing (7.6%), HoReCa (6.9%).
- **Visual 1.4: Working Capital Delinquency Decomposition**
  - *Visual Type:* Decomposition Tree.
  - *Root Value:* `[As-Of Open AR]`.
  - *Explain By:* `fact_ar_aging_monthly[aging_bucket]` $\to$ `dim_customer[customer_channel]` $\to$ `dim_customer[customer_name]`.
  - *Decision Enabled:* Identifies which customer accounts drive the 72.78% overdue receivables balance.

---

## 3. Page 2: Sales & Customer Intelligence

### 3.1 Page Objective & Business Purpose
Enables the Chief Commercial Officer (CCO) and Regional Sales Managers to analyze customer channel velocity, geographic demand concentration across Maharashtra, Goa, and Karnataka, trade discount dilution, and customer profitability concentration (Pareto Whale Curve).

### 3.2 Visual Specifications

- **Visual 2.1: Monthly Revenue Velocity & Seasonal Surge Corridor**
  - *Visual Type:* Area Chart.
  - *X-Axis:* `dim_date[month_year]` (Sorted by `date_key`).
  - *Y-Axis:* `[Net Sales Revenue]`.
  - *Secondary Line:* `[Total Trade Discounts]`.
  - *Shaded Regions:* Festive Surge (August–October shaded in Amber `#FFF2CC`).
  - *Decision Enabled:* Evaluates whether trade discounts expand during festival volume peaks.
- **Visual 2.2: Customer Profitability Whale Curve (Pareto 80/20 Analysis)**
  - *Visual Type:* Line Chart.
  - *X-Axis:* Cumulative Customer Percentile (`0%` to `100%`, sorted by profitability).
  - *Y-Axis:* Cumulative Gross Profit Share %.
  - *Reference Point:* `20% of Customers generate 48.6% of Gross Profit`.
  - *Decision Enabled:* Prevents over-discounting to low-margin institutional bulk buyers.
- **Visual 2.3: Channel Performance & Margin Matrix**
  - *Visual Type:* Matrix Visual.
  - *Rows:* `dim_customer[customer_channel]` $\to$ `dim_customer[customer_tier]`.
  - *Values:* `[Net Sales Revenue]`, `[Total Volume Sold (MT)]`, `[Average Selling Price (ASP)]`, `[Gross Profit Amount]`, `[Gross Margin %]`, `[Effective Discount %]`.
  - *Conditional Formatting:* Data bars on Revenue (Blue); Background color scale on Gross Margin % (Red-Yellow-Green from 9.5% to 18.0%).
- **Visual 2.4: Geographic Revenue Distribution (Western India Corridor)**
  - *Visual Type:* Filled Map / Clustered Horizontal Bar Chart.
  - *Y-Axis:* `dim_customer[state]` $\to$ `dim_customer[city]`.
  - *X-Axis:* `[Net Sales Revenue]`.
  - *Color Saturation:* `[Gross Margin %]`.
  - *Key Markets:* Mumbai, Pune, Kolhapur (MH: 58.2%); Panaji, Margao (GA: 22.4%); Belagavi, Hubballi, Mangalore (KA: 19.4%).
- **Visual 2.5: Top 15 Customer Account Ranking**
  - *Visual Type:* Table.
  - *Columns:* `Customer ID`, `Customer Name`, `Channel`, `Tier`, `Total Revenue (₹)`, `Volume (kg)`, `Realized ASP (₹/kg)`, `Gross Margin %`.

---

## 4. Page 3: Product & Pricing Intelligence

### 4.1 Page Objective & Business Purpose
Enables the Pricing Director and Merchandising Lead to evaluate grade-level unit economics, list-price realization vs trade discounts, unit cash contribution (₹/kg), and product velocity across CEPCI grades.

### 4.2 Visual Specifications

- **Visual 3.1: CEPCI Grade Volume Mix vs Realized ASP**
  - *Visual Type:* Clustered Column and Line Chart.
  - *X-Axis:* `dim_product[sku_code]` (Sorted by Volume MT DESC: `JH-10K`, `W320-10K`, `W240-10K`, `SWP-10K`, `LWP-10K`, `W210-10K`, `W450-10K`, etc.).
  - *Column Y-Axis:* `[Total Volume Sold (MT)]` (Slate `#2C3E50`).
  - *Line Y-Axis:* `[Average Selling Price (ASP)]` (Navy `#1F4E78`).
  - *Decision Enabled:* Examines whether volume is overly concentrated in discounted broken grades (`JH`, `SWP`, `LWP`).
- **Visual 3.2: Unit Gross Contribution Ranking (₹ / kg)**
  - *Visual Type:* Horizontal Bar Chart.
  - *Y-Axis:* `dim_product[product_name]`.
  - *X-Axis:* `[Gross Profit per kg]`.
  - *Color Encoding:* By `dim_product[grade_band]` (Premium Whole: Green `#276A3C`, Standard Whole: Blue `#1F4E78`, Brokens: Slate `#6C757D`).
  - *Benchmark Values:* `ROAST-10K` (₹ 208.50/kg), `W180-10K` (₹ 203.54/kg) down to `BB-10K` (₹ 36.39/kg).
- **Visual 3.3: Product Margin Matrix (Volume vs Gross Margin %)**
  - *Visual Type:* Scatter Plot (Bubble Chart).
  - *X-Axis:* `[Gross Margin %]` (Range: 7.0% to 22.0%).
  - *Y-Axis:* `[Total Volume Sold (MT)]` (Range: 0 to 200 MT).
  - *Bubble Size:* `[Gross Profit Amount]`.
  - *Legend:* `dim_product[grade_category]`.
  - *Quadrants:* Cash Cows (High Vol, Mid Margin: `W320`, `W240`), Profit Engines (Mid Vol, High Margin: `W210`, `W180`), Volume Fillers (High Vol, Low Margin: `JH`, `SWP`).
- **Visual 3.4: Grade Catalog Pricing & Trade Concession Audit**
  - *Visual Type:* Table.
  - *Columns:* `SKU Code`, `Product Name`, `Grade Category`, `Standard Cost (₹)`, `List Price (₹)`, `Realized ASP (₹)`, `Discount %`, `Gross Margin %`.

---

## 5. Page 4: Procurement & Supplier Intelligence

### 5.1 Page Objective & Business Purpose
Empowers the Head of Sourcing and Supply Chain Director to monitor landed sourcing spend, evaluate vendor Purchase Price Variance (PPV), track inward freight and handling logistics friction, and assess vendor delivery lead times.

### 5.2 Visual Specifications

- **Top KPI Cards (Row 1):**
  1. *Landed Procurement Spend:* `[Total Landed Procurement Spend]` $\to$ `₹ 580.45M` (Unfiltered) / `₹ 201.90M` (2025: Above Planning).
  2. *Logistics Burden %:* `[Logistics Burden %]` $\to$ `2.24%` (Target: 1.80%–2.50%).
  3. *Purchase Price Variance %:* `[Purchase Price Variance %]` $\to$ `-0.08%` (Target: ±2.50%).
  4. *Average Delivery Lead Time:* `[Average Realized Lead Time Days]` $\to$ `5.4 Days`.
  5. *Consignment Receipts:* `[Distinct Consignment Receipts]` $\to$ `294 Consignments`.
- **Visual 4.1: Landed Purchase Cost Composition (Base vs Logistics Friction)**
  - *Visual Type:* 100% Stacked Bar Chart.
  - *Y-Axis:* `dim_supplier[supplier_type]`.
  - *Values:* `[Total Base Procurement Spend]` (97.76%), `[Total Allocated Freight]` (1.87%), `[Total Allocated Handling]` (0.32%).
  - *Decision Enabled:* Highlights whether coastal processors (Sindhudurg) have lower freight friction than Karnataka port import houses (Mangalore).
- **Visual 4.2: Supplier Evaluation Matrix (Quality Rating vs PPV %)**
  - *Visual Type:* Scatter Plot (Bubble Chart).
  - *X-Axis:* `dim_supplier[quality_rating]` (Range: 3.5 to 5.0).
  - *Y-Axis:* `[Purchase Price Variance %]` (Range: -3.0% to +3.0%).
  - *Bubble Size:* `[Total Landed Procurement Spend]`.
  - *Legend:* `dim_supplier[quality_band]`.
  - *Reference Lines:* PPV = 0.0%, Quality Rating = 4.2.
  - *Decision Enabled:* Identifies premium suppliers charging unjustifiable price premiums vs cost-effective preferred millers.
- **Visual 4.3: Inward Transit Lead Time Distribution**
  - *Visual Type:* Clustered Column Chart.
  - *X-Axis:* `dim_supplier[lead_time_band]` (`Quick (<=3d)`, `Standard (4-7d)`, `Long (>7d)`).
  - *Y-Axis:* `[Total Inward Purchased (MT)]`.
  - *Legend:* `dim_supplier[supplier_type]`.
- **Visual 4.4: Supplier Procurement Ledger**
  - *Visual Type:* Table.
  - *Columns:* `Supplier ID`, `Supplier Name`, `Origin City`, `Rating`, `Consignments`, `Purchased (MT)`, `Landed Spend (₹)`, `Logistics Burden %`, `PPV %`.

---

## 6. Page 5: Inventory & Working Capital Intelligence

### 6.1 Page Objective & Business Purpose
Provides the Chief Operating Officer (COO) and Credit Controller with critical visibility into daily warehouse inventory valuation, seasonal stock buffer adequacy, order fill rates, historical accounts receivable aging waterfalls, and delinquent account watchlists.

### 6.2 Visual Specifications

- **Top KPI Cards (Row 1):**
  1. *Daily Inventory Asset Value:* `[Average Daily Inventory Value]` $\to$ `₹ 28.44M` (Corridor: ₹13.4M to ₹52.8M).
  2. *Annualized Inventory Turnover:* `[Annualized Inventory Turnover]` $\to$ `18.4× / yr` (Target: 16×–24×).
  3. *Days Sales of Inventory (DSI):* `[Days Sales of Inventory (DSI)]` $\to$ `19.8 Days` (Target: 15–22 Days).
  4. *Order Fill Rate % (Base Case):* `[Order Fill Rate %]` $\to$ `99.31%` (Only 6.36 MT unmet).
  5. *Overdue Accounts Receivable Ratio:* `[Overdue AR Ratio %]` $\to$ `72.78%` (2024-12-31) $\to$ `⚠️ WORKING-CAPITAL RISK`.
- **Visual 5.1: 1,096-Day Daily Perpetual Inventory Asset Valuation Corridor**
  - *Visual Type:* Line Chart.
  - *X-Axis:* `dim_date[calendar_date]`.
  - *Y-Axis:* `[Average Daily Inventory Value]`.
  - *Reference Lines:* Mean Valuation line (`₹ 28.44M`), Upper safety buffer (`₹ 45.0M`).
  - *Decision Enabled:* Confirms warehouse pre-stocking surge before festive demand (August–October) and post-festival inventory drawdown.
- **Visual 5.2: As-Of Historical Accounts Receivable Aging Waterfall**
  - *Visual Type:* Stacked Column Chart / Waterfall.
  - *X-Axis:* `fact_ar_aging_monthly[aging_bucket]` (Ordered: `Current (Not Due)`, `1-30 Days Overdue`, `31-60 Days Overdue`, `61-90 Days Overdue`, `Over 90 Days Overdue`).
  - *Y-Axis:* `[As-Of Open AR]`.
  - *Color Gradient:* Green (`Current`) $\to$ Amber (`1-30d`, `31-60d`) $\to$ Crimson Red (`61-90d`, `Over 90d`).
  - *Context Snapshot at 2024-12-31:*
    - Current: `₹ 9.25M` (27.2%)
    - 1–30 Days: `₹ 11.11M` (32.7%)
    - 31–60 Days: `₹ 7.58M` (22.3%)
    - 61–90 Days: `₹ 3.49M` (10.3%)
    - Over 90 Days: `₹ 2.55M` (7.5%)
  - *Total Open AR:* `₹ 33.98M` (Overdue: ₹ 24.73M / 72.78%).
- **Visual 5.3: Historical 36-Month Accounts Receivable & Overdue Trend**
  - *Visual Type:* Line Chart.
  - *X-Axis:* `dim_date[month_year]` (36 month-ends).
  - *Line 1:* `[As-Of Open AR]` (Navy `#1F4E78`).
  - *Line 2:* `[Overdue AR Amount]` (Crimson `#C00000`).
  - *Decision Enabled:* Tracks chronic growth of past-due customer debt requiring credit intervention.
- **Visual 5.4: Delinquent Customer Account Watchlist**
  - *Visual Type:* Table.
  - *Columns:* `Customer ID`, `Customer Name`, `Channel`, `Tier`, `Open Balance (₹)`, `Overdue Balance (₹)`, `Days Past Due`, `Aging Bucket`.
  - *Filter:* `fact_ar_aging_monthly[is_overdue] = 1`.
  - *Sort:* `Overdue Balance DESC`.

---

## 7. Slicers, Interactions & Drill-Through Architecture

### 7.1 Cross-Page Slicers:
- **Calendar Year Slicer:** Slices all measures across `2023`, `2024`, `2025`, or `All`.
- **Month-Year Slicer:** Enables monthly slicing on detailed operational pages.
- **Customer Channel Slicer:** Multi-select filtering across the 5 trade channels.
- **Grade Band Slicer:** Filter by `Premium Whole`, `Standard Whole`, `Economy Whole`, `Brokens & Splits`.

### 7.2 Drill-Through Pages:
1. **Customer Deep-Dive Drill-Through:** Right-clicking any customer in Page 2 or Page 5 filters a customer-specific detail view showing their complete 36-month sales history, credit limit utilization, invoice aging status, and payment remittance log.
2. **SKU Lot & Cost Drill-Through:** Right-clicking any SKU on Page 3 navigates to an SKU lot ledger displaying moving-average cost walk-forward, recent consignment GRNs, on-hand warehouse batches, and stock age duration.

