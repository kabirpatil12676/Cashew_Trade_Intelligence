# POWER BI DASHBOARD WIREFRAMES & REPORT DESIGN SPECIFICATION
## Cashew Trade Intelligence — Konkan Kernel Traders
**Production 5-Page Executive BI Report Suite: Layouts, Visual Hierarchy, Card Placements & DAX Bindings**

---

> [!NOTE]
> **SYNTHETIC DATA DISCLOSURE:**  
> All visuals, metrics, KPIs, customer balances, and operational insights in this report suite represent deterministic synthetic data (`SEED = 42`) created for professional portfolio demonstration.

---

## 1. Design System & Global Canvas Guidelines

- **Canvas Size:** 16:9 Standard High Definition (`1920 × 1080 px`).
- **Color Palette (Enterprise Corporate):**
  - **Dominant Primary:** Deep Classic Navy (`#1F4E78`) — Header banners, major chart series.
  - **Secondary Accent:** Slate Steel (`#2C3E50`) — Supporting visual cards, secondary axes.
  - **Neutral Canvas Background:** Pale Platinum Gray (`#F4F6F9`) — Non-distracting clean background.
  - **Card / Visual Container Fill:** Pure White (`#FFFFFF`) with 1px border (`#E0E4E8`) and subtle 2px drop-shadow.
  - **Success / Positive Variance:** Forest Emerald (`#276A3C`).
  - **Alert / Overdue / High Risk:** Crimson Ruby (`#C00000`).
  - **Warning / Review:** Amber Ochre (`#D9822B`).
- **Typography:**
  - Page Titles: Segoe UI / Aptos Bold, 20pt.
  - Section Headings: Segoe UI Semibold, 13pt.
  - KPI Card Primary Value: Segoe UI Bold, 24pt.
  - KPI Secondary / Variance Label: Segoe UI, 10pt.
  - Axis Labels & Data Labels: Segoe UI, 9pt.
- **Global Slicers Banner (Top Header Row, Y: 0 to 75px):**
  - Calendar Year (Tile / Button bar: `2023`, `2024`, `2025`, `All`).
  - Trading Season Dropdown (`All`, `Pre-Festive Stocking`, `Festive Peak`, `Domestic Wedding`, `Summer Lean`).
  - Customer Channel Multi-Select (`Retail Shop`, `Wholesaler`, `Bakery Chains`, `HoReCa`, `Food Manufacturer`).
  - Product Grade Band Dropdown (`Premium Whole`, `Standard Whole`, `Economy Whole`, `Brokens & Splits`, `Value-Added`).
  - Clear All Slicers Icon & Executive Date Timestamp (`Refreshed as of: 2025-12-31`).

---

## 2. Page 1: Executive Overview & Commercial Performance
**Target Audience:** Managing Director, Chief Executive Officer, Chief Commercial Officer (CCO)  
**Core Business Objective:** High-level enterprise health check spanning ex-GST revenue growth, volume velocity, realized pricing power, and gross margin discipline across the 3-year trading history.

### 2.1 Visual Grid Layout Wireframe (1920 × 1080)

```
+----------------------------------------------------------------------------------------------------+
| [GLOBAL SLICERS BANNER]: Year [2023|2024|2025] | Season [All v] | Channel [All v] | Grade [All v]   |
+----------------------------------------------------------------------------------------------------+
| [CARD 1]           | [CARD 2]         | [CARD 3]         | [CARD 4]         | [CARD 5]             |
| Net Sales Revenue  | Total Volume MT  | Realized ASP/kg  | Blended Margin % | Trailing DSO         |
| ₹ 2,188.72M        | 3,098.46 MT      | ₹ 706.39 / kg    | 13.44%           | 82.3 Days            |
| YoY: -7.07% (2025) | YoY: -7.38%      | Target: ₹680-730 | Target: 12.5-14.5| Alert: > 42 Days     |
+----------------------------------------------------------------------------------------------------+
| [VISUAL 1: DUAL-AXIS COMBO CHART] (Width: 62%, Height: 440px) | [VISUAL 2: DONUT CHART] (Width: 36%)|
| Monthly Revenue & Gross Margin Trend (2023-2025)             | Revenue Mix by Grade Band           |
| - Primary Y-Axis (Columns): Net Sales Revenue (₹ M)          | - Standard Wholes: ~38%             |
| - Secondary Y-Axis (Line): Realized Gross Margin %           | - Brokens & Splits: ~31%            |
| - Visual Clues: Shaded Festive Peak Bands (Aug-Oct)          | - Premium Wholes: ~18%              |
|                                                              | - Economy & Processed: ~13%         |
+----------------------------------------------------------------------------------------------------+
| [VISUAL 3: MATRIX WITH DATA BARS] (Width: 50%, Height: 420px) | [VISUAL 4: MAP / REGIONAL BARS]    |
| Commercial Channel Performance Matrix                        | Regional Geographic Distribution    |
| - Columns: Invoices, Volume (MT), Revenue, ASP, GM%, AOV     | - Top Districts: Kolhapur, Pune,    |
| - Conditional Formatting: Green/Red data bars on GM%         |   Mumbai, Belagavi, North Goa       |
| - Hierarchy: Channel Group -> Customer Channel -> Top Tier   | - Color saturation: Net Sales Rev   |
+----------------------------------------------------------------------------------------------------+
```

### 2.2 Detailed Visual Specifications & DAX Bindings
1. **KPI Cards (Row 1, Y: 85 to 175px):**
   - Card 1: `[Net Sales Revenue]` with trend sparkline and `[YoY Revenue Growth %]`.
   - Card 2: `[Total Volume Sold (MT)]` formatted as `#,##0.0 MT`.
   - Card 3: `[Average Selling Price (ASP)]` with target indicator line (`₹ 700.00`).
   - Card 4: `[Gross Margin %]` formatted as `0.00%` with conditional background (Green if $\ge 12.50\%$, Orange if $< 12.50\%$).
   - Card 5: `[Days Sales Outstanding (DSO)]` with red alert badge (`> 42 Days`).
2. **Visual 1 (Line & Clustered Column Chart):**
   - X-Axis: `dim_date[month_year]` (Sorted by Month Key).
   - Column Series: `[Net Sales Revenue]`.
   - Line Series: `[Gross Margin %]` (Format as %, Secondary Y-Axis, Range 8% to 18%).
   - Tooltips: `[Cost of Goods Sold (COGS)]`, `[Gross Profit Amount]`, `[Total Volume Sold (MT)]`.
3. **Visual 2 (Donut / Treemap):**
   - Category: `dim_product[grade_band]`.
   - Values: `[Net Sales Revenue]`.
   - Detail Label: Category + Percent of Total.
4. **Visual 3 (Financial Matrix):**
   - Rows: `dim_customer[customer_channel]` -> `dim_customer[customer_tier]`.
   - Values: `[Distinct Invoices Billed]`, `[Total Volume Sold (MT)]`, `[Net Sales Revenue]`, `[Average Selling Price (ASP)]`, `[Gross Margin %]`, `[Average Order Value]`.
5. **Visual 4 (Filled Map / Clustered Bar Chart):**
   - Category: `dim_customer[district]`, Subtitle: `dim_customer[state]`.
   - Metric: `[Net Sales Revenue]`, Tooltip: `[Gross Margin %]`.

---

## 3. Page 2: Procurement & Landed Cost Intelligence
**Target Audience:** Head of Sourcing, Supply Chain Director, Commercial Sourcing Lead  
**Core Business Objective:** Monitor raw cashew sourcing spend, evaluate supplier delivery quality, isolate inward logistics friction (freight & handling), and track Purchase Price Variance (PPV) against benchmark standard costs.

### 3.1 Visual Grid Layout Wireframe (1920 × 1080)

```
+----------------------------------------------------------------------------------------------------+
| [GLOBAL SLICERS BANNER]: Year [2023|2024|2025] | Supplier [All v] | Quality Tier | Origin State     |
+----------------------------------------------------------------------------------------------------+
| [CARD 1]           | [CARD 2]         | [CARD 3]         | [CARD 4]         | [CARD 5]             |
| Total Landed Spend | Purchased Volume | Sourcing Rate/kg | Logistics Burden | Purchase Variance PPV|
| ₹ 1,887.15M        | 3,084.92 MT      | ₹ 611.73 / kg    | 2.2600%          | +0.12% vs Standard   |
| 3-Year Sourcing    | 961 Consignments | Base: ₹ 598.21   | Target: 1.8-2.5% | Target: ± 2.50%      |
+----------------------------------------------------------------------------------------------------+
| [VISUAL 1: WATERFALL / BULLET CHART] (Width: 50%, Height: 440px)| [VISUAL 2: STACKED BAR CHART]     |
| Procurement Price Variance (PPV) by Product Grade Band         | Logistics Friction by Origin State  |
| - Actual Base Price vs Benchmark Standard Cost (₹/kg)          | - Freight vs Handling per MT        |
| - Shows Positive (Unfavorable) / Negative (Favorable) Variances| - Sindhudurg vs Mangalore vs Goa   |
+----------------------------------------------------------------------------------------------------+
| [VISUAL 3: SCATTER QUADRANT CHART] (Width: 55%, Height: 420px) | [VISUAL 4: HORIZONTAL GAUGE/BARS]  |
| Supplier Performance Matrix (Quality Rating vs PPV %)         | Lead Time Realization by Supplier   |
| - X-Axis: Quality Rating (1.0 to 5.0)                         | - Contracted vs Realized Transit    |
| - Y-Axis: Purchase Price Variance % (-5% to +5%)              | - Fast Transit (<=3d) vs Delayed    |
| - Bubble Size: Total Landed Procurement Spend                 | - Preferred Supplier Badge Filter   |
+----------------------------------------------------------------------------------------------------+
```

### 3.2 Detailed Visual Specifications & DAX Bindings
1. **KPI Cards (Row 1):**
   - Card 1: `[Total Landed Procurement Spend]`.
   - Card 2: `[Total Inward Purchased (MT)]`.
   - Card 3: `[Average Landed Sourcing Cost]` (₹/kg).
   - Card 4: `[Logistics Burden %]` with target benchmark range (`1.80% - 2.50%`).
   - Card 5: `[Purchase Price Variance %]` with neutral green condition if within $\pm 2.50\%$.
2. **Visual 1 (Variance Waterfall / Clustered Bar):**
   - Y-Axis: `dim_product[grade_code]`.
   - Bars: `[Total Base Procurement Spend]` vs `[Benchmark Standard Spend]`.
   - Variance Label: `[Purchase Price Variance %]`.
3. **Visual 2 (100% Stacked Bar):**
   - Category: `dim_supplier[state]` -> `dim_supplier[city]`.
   - Series 1: `[Total Allocated Freight]`.
   - Series 2: `[Total Allocated Handling]`.
   - Data Label: Absolute Logistics Spend per Metric Ton (`₹/MT`).
4. **Visual 3 (Supplier Strategic Quadrant):**
   - X-Axis: `AVERAGE(dim_supplier[quality_rating])`.
   - Y-Axis: `[Purchase Price Variance %]`.
   - Size: `[Total Landed Procurement Spend]`.
   - Quadrant Reference Lines: X = 4.0 (Quality Threshold), Y = 0.0% (Cost Benchmark).
   - High Performer Quadrant: High Quality (> 4.0) & Favorable PPV (< 0.0%).
5. **Visual 4 (Table / Bullet):**
   - Supplier Name, Quality Band, Total Consignments, Total Spend, `[Average Realized Lead Time Days]`.

---

## 4. Page 3: Inventory Valuation, Stockout & Ageing Dynamics
**Target Audience:** Warehouse Operations Manager, Supply Chain Controller, Financial Controller  
**Core Business Objective:** Direct resolution to executive inquiries: *"Are whole kernels running out during festival surges? Are high-value grades ageing beyond 60 days in our Kolhapur warehouse?"*

### 4.1 Visual Grid Layout Wireframe (1920 × 1080)

```
+----------------------------------------------------------------------------------------------------+
| [GLOBAL SLICERS BANNER]: Year [2023|2024|2025] | Grade Code [All v] | Age Bracket | Stockout Only  |
+----------------------------------------------------------------------------------------------------+
| [CARD 1]           | [CARD 2]         | [CARD 3]         | [CARD 4]         | [CARD 5]             |
| Closing Stock Value| Annual Turnover  | Days Sales (DSI) | Stockout Rate %  | Order Fill Rate %    |
| ₹ 12.20M (Current) | 50.27× / year    | 7.3 Days         | 1.34%            | 57.00% (Annual)      |
| On-Hand: 16.2 MT   | Ultra-Lean Model | Lean Buffer      | Zero-Stock Days  | Festive Gap Visible  |
+----------------------------------------------------------------------------------------------------+
| [VISUAL 1: AREA & BAND CHART] (Width: 60%, Height: 440px)     | [VISUAL 2: STACKED WATERFALL BARS]  |
| Daily Portfolio Inventory Valuation vs Reorder Level (36 Mos) | FIFO Physical Stock Ageing Bands    |
| - Primary Area: Closing Inventory Valuation (₹)              | - Current (0-30d): 88.5%            |
| - Constant Lines: Average Inventory (₹11.8M), Reorder Corridor| - 31-60 Days: 8.0%                  |
| - Visual Spikes: Inward Consignment Receipts vs Dispatches   | - Aged > 60 Days: 3.45% (Alert)     |
+----------------------------------------------------------------------------------------------------+
| [VISUAL 3: HEATMAP MATRIX] (Width: 55%, Height: 420px)        | [VISUAL 4: SCATTER / BUBBLE CHART]  |
| Unfulfilled Festive Demand & Lost Sales by Grade (kg)        | Stock Velocity vs Gross Margin %    |
| - Rows: 14 SKUs (W180, W210, W240, W320, JH, etc.)            | - X-Axis: Annualized Turnover (×)   |
| - Columns: Trading Seasons (Pre-Festive Stocking, Festive)   | - Y-Axis: Realized Gross Margin %   |
| - Color Gradient: Red saturation on heavy unfulfilled demand | - Fast-Moving High-Margin Stars     |
+----------------------------------------------------------------------------------------------------+
```

### 4.2 Detailed Visual Specifications & DAX Bindings
1. **KPI Cards (Row 1):**
   - Card 1: `[Closing Inventory Valuation]` and `[Closing Stock Quantity (kg)]`.
   - Card 2: `[Annualized Inventory Turnover]` formatted as `#,##0.00 ×`.
   - Card 3: `[Days Sales of Inventory (DSI)]` formatted as `#,##0.0 Days`.
   - Card 4: `[Stockout Rate %]`.
   - Card 5: `[Order Fill Rate %]` with orange warning state during peak festival months.
2. **Visual 1 (Timeline Area Chart):**
   - X-Axis: `dim_date[calendar_date]`.
   - Y-Axis: `[Closing Inventory Valuation]`.
   - Reference Line: `[Average Daily Inventory Value]`.
   - Tooltips: Daily Inward Receipts, Daily Dispatches, Closing Stock kg.
3. **Visual 2 (Horizontal Stacked Bar):**
   - Category: `fact_stock_age_monthly[sku_code]`.
   - Series: `fact_stock_age_monthly[age_bucket]` (`0-30 Days`, `31-60 Days`, `61-90 Days`, `Over 120 Days`).
   - Value: `SUM(fact_stock_age_monthly[remaining_qty_kg])`.
   - Highlight: Red indicator on `> 60 Days` bucket answering management's specific risk inquiry.
4. **Visual 3 (Heatmap Matrix):**
   - Rows: `dim_product[grade_code]`.
   - Columns: `dim_date[trading_season]`.
   - Values: `[Unfulfilled Demand Volume (kg)]` & `[Opportunity Revenue Lost]`.
   - Color Scale: Light pink (`#FFF0F0`) to deep crimson (`#990000`).
5. **Visual 4 (Portfolio Quadrant):**
   - X-Axis: `[Annualized Inventory Turnover]`.
   - Y-Axis: `[Gross Margin %]`.
   - Bubble Size: `[Net Sales Revenue]`.
   - Color: `dim_product[grade_band]`.

---

## 5. Page 4: Accounts Receivable, Aging & Cash Flow Risk
**Target Audience:** Chief Financial Officer (CFO), Treasury Manager, Credit Risk Committee  
**Core Business Objective:** Monitor customer debt maturity, track overdue accounts against agreed terms, reconstruct historical receivables across past milestones, and evaluate cash collection efficiency.

### 5.1 Visual Grid Layout Wireframe (1920 × 1080)

```
+----------------------------------------------------------------------------------------------------+
| [GLOBAL SLICERS BANNER]: Year [2023|2024|2025] | Month [Dec v] | Customer Tier | Channel [All v]    |
+----------------------------------------------------------------------------------------------------+
| [CARD 1]           | [CARD 2]         | [CARD 3]         | [CARD 4]         | [CARD 5]             |
| As-Of Open AR      | Overdue AR Debt  | Overdue Ratio %  | Reconstructed DSO| Collection Index CEI |
| ₹ 168.23M          | ₹ 137.26M        | 81.59%           | 82.3 Days        | 83.98% (2025)        |
| End of 2025 State  | 145 Invoices Past| Benchmark: < 15% | Terms: 30-45 Days| Target: 85.0% - 92.0%|
+----------------------------------------------------------------------------------------------------+
| [VISUAL 1: STACKED COLUMN & LINE CHART] (Width: 62%, Height: 440px)| [VISUAL 2: DONUT CHART]        |
| Reconstructed Monthly AR Aging Waterfall & DSO Trend (36 Mos)     | AR Aging Bracket Distribution  |
| - Columns: Current (Not Due), 1-30d, 31-60d, 61-90d, >90d         | - Current: 18.4%               |
| - Secondary Line: As-Of DSO (Days) Climbing from 55d to 82d       | - 1-30d Overdue: 26.8%         |
| - Historical Milestone: 2024-12-31 Callout Box                    | - >30d Chronic Overdue: 54.8%  |
+----------------------------------------------------------------------------------------------------+
| [VISUAL 3: DELINQUENCY TABLE] (Width: 55%, Height: 420px)        | [VISUAL 4: WATERFALL CASH FLOW] |
| Top 15 Customer Delinquency Risk Accounts                        | Cash Collection Bridge (CEI)   |
| - Customer Name, Tier, Terms, Open AR, Overdue AR, Overdue %, DPD| - Opening AR + Credit Sales     |
| - Red Conditional Text on Accounts with Overdue Ratio > 75%      |   - Collections = Ending AR    |
+----------------------------------------------------------------------------------------------------+
```

### 5.2 Detailed Visual Specifications & DAX Bindings
1. **KPI Cards (Row 1):**
   - Card 1: `[As-Of Open AR]`.
   - Card 2: `[Overdue AR Amount]` with red text.
   - Card 3: `[Overdue AR Ratio %]` formatted as `0.00%` (Critical Alert: $> 22.0\%$).
   - Card 4: `[Days Sales Outstanding (DSO)]` formatted as `#,##0.0 Days`.
   - Card 5: `[Collection Efficiency Index (CEI)]` with amber status indicator.
2. **Visual 1 (Historical AR Aging & DSO Trend):**
   - X-Axis: `dim_date[month_year]` (Month-end snapshots).
   - Column Stacks: `[Current AR Not Due]`, `Overdue 1-30d`, `Overdue 31-60d`, `Overdue 61-90d`, `Overdue > 90d`.
   - Line Series: `[Days Sales Outstanding (DSO)]` on secondary axis.
3. **Visual 2 (Aging Donut):**
   - Slices: `fact_ar_aging_monthly[aging_bucket]`.
   - Values: `[As-Of Open AR]`.
   - Colors: Green for Current, Yellow for 1-30d, Orange for 31-60d, Dark Red for >90d.
4. **Visual 3 (Customer Exposure Matrix):**
   - Rows: `dim_customer[customer_name]`.
   - Values: `dim_customer[customer_tier]`, `dim_customer[credit_terms_days]`, `[As-Of Open AR]`, `[Overdue AR Amount]`, `[Overdue AR Ratio %]`, `MAX(fact_ar_aging_monthly[days_past_due])`.
   - Filter: Top 15 by `[Overdue AR Amount]`.
5. **Visual 4 (Cash Settlement Waterfall):**
   - Categories: `Opening AR`, `Credit Sales In Window`, `Calculated Collections` (negative bar), `Ending AR`.

---

## 6. Page 5: Customer & Channel Profitability Deep-Dive
**Target Audience:** Commercial Strategy Lead, National Sales Manager, Merchandising Lead  
**Core Business Objective:** Analyze customer contribution concentration, evaluate trade discount dilution, investigate channel-specific margin profiles, and uncover high-volume accounts eroding gross margins.

### 6.1 Visual Grid Layout Wireframe (1920 × 1080)

```
+----------------------------------------------------------------------------------------------------+
| [GLOBAL SLICERS BANNER]: Year [2023|2024|2025] | Customer Tier | Trade Channel | Region [All v]     |
+----------------------------------------------------------------------------------------------------+
| [VISUAL 1: WHALE CURVE / PARETO CUMULATIVE PROFIT] (Width: 60%, Height: 460px)                     |
| Customer Profitability Concentration (Whale Curve)                                                 |
| - X-Axis: Customers ranked by Gross Profit (Highest to Lowest)                                     |
| - Primary Y-Axis (Columns): Individual Customer Gross Profit (₹)                                    |
| - Secondary Y-Axis (Line): Cumulative Gross Profit % (80/20 Rule Analysis)                         |
| - Finding: Top 20% of customer accounts generate ~68% of enterprise gross profit                   |
+----------------------------------------------------------------------------------------------------+
| [VISUAL 2: PRICING WATERFALL] (Width: 38%, Height: 460px)                                          |
| Price Realization & Trade Discount Dilution                                                        |
| - Catalog Base List Price (₹765/kg benchmark)                                                      |
| - Less: Commercial Trade Discounts (-₹25/kg)                                                       |
| - Equals: Realized Average Selling Price (₹706/kg)                                                 |
| - Less: MAC Inventory Sourcing Cost (-₹611/kg)                                                     |
| - Equals: Realized Gross Profit (₹95/kg / 13.44%)                                                  |
+----------------------------------------------------------------------------------------------------+
| [VISUAL 3: CHANNEL AFFINITY HEATMAP] (Width: 50%, Height: 420px) | [VISUAL 4: TOP ACCOUNTS MATRIX]   |
| Grade Affinity by Trade Channel (% Revenue Mix)                 | Customer Commercial Tier Scorecard |
| - Bakeries & Sweet Chains -> Brokens & Splits (JH, LWP, BB)     | - Top Tier 1 Wholesalers vs Tier 3 |
| - HoReCa & Hotels -> Premium Whole Kernels (W180, W210)         | - Revenue, Volume, Margin %, DSO   |
| - Retail Stores -> Value-Added Consumer Cartons & Roasts        | - High-Risk Low-Margin Flagging    |
+----------------------------------------------------------------------------------------------------+
```

### 6.2 Detailed Visual Specifications & DAX Bindings
1. **Visual 1 (Pareto / Whale Curve):**
   - X-Axis: `dim_customer[customer_name]` (Ordered by `[Gross Profit Amount]` DESC).
   - Columns: `[Gross Profit Amount]`.
   - Line: `Cumulative Gross Profit %` (Calculated using window cumulative DAX).
2. **Visual 2 (Pricing Bridge Waterfall):**
   - Steps: Catalog List Spend -> Total Discounts (negative) -> Net Realized Sales Revenue -> Total COGS (negative) -> Gross Profit Amount.
3. **Visual 3 (Matrix Heatmap):**
   - Rows: `dim_customer[customer_channel]`.
   - Columns: `dim_product[grade_band]`.
   - Values: `% Share of Channel Revenue`.
   - Cell Formatting: Background color scales by channel concentration.
4. **Visual 4 (Customer Account Drill-Through Table):**
   - Columns: `Customer ID`, `Customer Name`, `Channel`, `Tier`, `State`, `[Net Sales Revenue]`, `[Gross Profit Amount]`, `[Gross Margin %]`, `[Days Sales Outstanding (DSO)]`, `[Effective Discount %]`.
   - Drill-through target page allowing deep-dive into individual invoice histories.

---

## 7. Report Interactivity, Navigation & Bookmarks

1. **Top Navigation Ribbon:**
   - 5 Navigation Buttons: `Overview`, `Procurement`, `Inventory & Ageing`, `Receivables & Risk`, `Customer Profitability`.
   - Active state formatting with dark navy fill (`#1F4E78`) and white text.
2. **Cross-Filtering Behavior:**
   - Selecting a customer channel on Page 1 cross-filters all subsequent visual cards.
   - Selecting an individual grade band on Page 3 filters unfulfilled demand and physical layers.
3. **Dedicated Tooltip Pages:**
   - `TT_Grade_Performance`: Hovering over any grade band surfaces a miniature sparkline of monthly ASP vs MAC, volume trend, and active SKU list.
   - `TT_Customer_Aging`: Hovering over a delinquent customer surfaces an open invoice age breakdown and payment terms compliance status.
4. **Mobile Layout Optimization:**
   - Responsive single-column vertical layout configured for Power BI Mobile app viewing across executive phones and tablets.

