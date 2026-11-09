# INVENTORY & WORKING CAPITAL METHODOLOGY AUDIT REPORT
## Cashew Trade Intelligence — Konkan Kernel Traders
**Document:** `docs/INVENTORY_METHODOLOGY_AUDIT.md`  
**Role:** Senior Inventory Analytics Consultant & Financial Data Auditor  
**Audit Snapshot:** Certified against SQLite database snapshot `data/database/cashew_trade.db`  
**Date:** November 9, 2026  
**Status:** **AUTHORITATIVE METHODOLOGY SPECIFICATION**

---

> [!IMPORTANT]
> ### ⚠️ SYNTHETIC DATA GOVERNANCE & PRIVACY DISCLOSURE
> All business records, customer identities, supplier transactions, inventory movements, and financial values in this report are **100% synthetically generated** using a deterministic simulation engine anchored to **`SEED = 42`**. No real-world commercial records, proprietary prices, or confidential counterparty details were utilized.

---

## 1. Executive Summary: The Inventory Turnover & DSI Discrepancy

### 1.1 The Reported Discrepancy
An independent review of earlier audit documentation (`docs/FINAL_QUALITY_AUDIT.md`) identified a significant numerical divergence against current production analytical queries (`sql/04_kpi_queries.sql`, `reports/phase2_kpi_report.md`, and `powerbi/dax_measures.dax`):

| Evaluation Window | Earlier Reported Turnover (KPI-13) | Current Certified Turnover (KPI-13) | Earlier Reported DSI (KPI-14) | Current Certified DSI (KPI-14) | Variance Diagnosis |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **2023** | 17.8× / yr | **7.15× / yr** | 20.5 Days | **51.0 Days** | -10.65× / +30.5 d |
| **2024** | 18.2× / yr | **6.37× / yr** | 20.1 Days | **57.3 Days** | -11.83× / +37.2 d |
| **2025** | 19.1× / yr | **6.39× / yr** | 19.1 Days | **57.1 Days** | -12.71× / +38.0 d |
| **3-Year Blended** | **18.4× / yr** | **6.61× / yr** | **19.8 Days** | **55.2 Days** | **-11.79× / +35.4 d** |

---

### 1.2 Root-Cause Analysis: Mathematical & Historical Forensic Walkthrough

The root cause of this discrepancy was forensicly traced through the repository's version history and simulation architecture:

1. **Pre-Audit Baseline (Severe Inventory Starvation & Micro-Buffers):**
   - In the initial uncalibrated simulation (`commit 9407962a`), customer order volumes were inflated to ~1,030 MT/year (~₹730M revenue).
   - Simultaneously, warehouse replenishment thresholds were statically throttled (`min_reorder_point_kg = 2,500 kg`), holding on-hand inventory to an average of only **~18 MT (₹ 11.8M)** across 14 SKUs.
   - This severely starved warehouse produced a **57.0% order fill rate** and **2,656 MT of unmet customer demand**.
   - With annual COGS at ~₹620M–₹661M against an ~₹11.8M inventory base, turnover was calculated at **50.3×–56.8× / yr** (DSI = **6.4–7.3 days**).

2. **The "Option A" Business Scale Recalibration & Buffer Stock Realism:**
   - During the comprehensive quality audit, the business scale was calibrated down to the approved commercial target of **~305 MT/year** (Net Revenue: ~₹215M/year; COGS: ~₹188M/year).
   - Crucially, to solve the 57% fill-rate defect and establish a realistic Base Case, `src/generator/simulation.py` introduced **seasonal pre-stocking headroom (+30% in June–July)** and **safety buffer protection**.
   - Real-world wholesale cashew trading requires an operational inventory buffer:
     - Lead times from coastal millers (Ratnagiri/Sindhudurg) and port importers (Goa/Mangalore) average **7.8 days** (ranging up to **14 days** during monsoon transit).
     - Festive demand (Aug–Oct) surges by **+40% to +80%**.
     - Carrying an operational inventory buffer of **~47 MT (~₹28.44M)** across 14 SKUs is necessary to maintain a **99.31% fill rate** without stockouts.

3. **Origin of the 18.4× / 19.8 Days Vestige:**
   - In the audit transition table in `docs/FINAL_QUALITY_AUDIT.md`, an intermediate draft calculated turnover by taking the **recalibrated annual COGS (~₹188.2M)** and dividing it by an **under-buffered/starved inventory assumption of ~₹10.2M (~16.5 MT)**:
     $$\text{Turnover} = \frac{₹ 188,200,000}{₹ 10,217,000} \approx \mathbf{18.4\times} \quad \implies \quad \text{DSI} = \frac{365}{18.4} \approx \mathbf{19.8\text{ Days}}$$
   - Operating at 18.4× turnover with a 19.8-day buffer is **operationally impossible** for a 305 MT/year cashew distributor facing 8–14 day supplier lead times and 80% seasonal surges. A 19.8-day buffer would inevitably trigger continuous warehouse stockouts (returning to the 57% fill-rate failure).

4. **Certified Database Reality:**
   - In `data/database/cashew_trade.db`, the 15,344 daily snapshots in `fact_inventory_daily` contain the actual perpetual inventory balances supporting the 99.31% Base Case.
   - The time-weighted average daily inventory value across all 1,096 calendar days is **₹ 28,435,065.99** (~₹ 28.44M).
   - Dividing 3-year sales COGS (**₹ 564,501,668.60**) by average daily inventory across 1,096 days yields the true, mathematically authoritative result:
     $$\mathbf{\text{Annualized Turnover} = 6.61\times / \text{yr}} \quad \text{and} \quad \mathbf{\text{DSI} = 55.2\text{ Days}}$$
   - This aligns with the target planning band specified in the original metric definition (`docs/KPI_DEFINITIONS.md`, lines 551–552):
     - **Target Planning Turnover:** `6.5× – 8.5× / yr`
     - **Target Planning DSI:** `42 – 55 Days`

---

## 2. Definitive Mathematical Proof & Methodology

### 2.1 The Daily Portfolio Snapshot Aggregation Method (Approved Standard)
Because `fact_inventory_daily` records daily snapshots per SKU (14 SKUs × 1,096 days = 15,344 rows), calculating the average inventory requires a two-step aggregation:
- **Step 1 (Daily Cross-SKU Sum):** For each calendar date $t$, sum the closing inventory value across all active SKUs:
  $$V(t) = \sum_{i=1}^{14} \text{inventory\_value}_{i, t}$$
- **Step 2 (Time-Weighted Window Mean):** Calculate the arithmetic mean of $V(t)$ over the $D$ calendar days in the evaluation window:
  $$\overline{V} = \frac{1}{D} \sum_{t=1}^{D} V(t)$$
- **Step 3 (Annualized Turnover & DSI):**
  $$\text{Annualized Inventory Turnover} = \frac{\left(\frac{\text{Sales COGS in Window}}{D}\right) \times 365}{\overline{V}}$$
  $$\text{Days Sales of Inventory (DSI)} = \frac{\overline{V}}{\left(\frac{\text{Sales COGS in Window}}{D}\right)} = \frac{D \times \overline{V}}{\text{Sales COGS in Window}}$$

### 2.2 Independent Reconciliation Table (SQL Ground Truth)

| Year | Calendar Days ($D$) | Average Daily Stock Qty (kg) | Average Daily Inv Value ($\overline{V}$) | Sales Volume Sold (kg) | Sales COGS Amount (₹) | Quantity Turnover (kg/kg) | Certified Value Turnover (×) | Certified DSI (Days) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2023** | 365 | 41,067.68 kg | ₹ 25,415,008.81 | 295,218.11 kg | ₹ 181,792,628.79 | 7.19× | **7.15×** | **51.0 Days** |
| **2024** | 366 | 49,215.96 kg | ₹ 29,525,481.93 | 304,826.32 kg | ₹ 188,679,436.02 | 6.18× | **6.37×** | **57.3 Days** |
| **2025** | 365 | 50,773.20 kg | ₹ 30,361,719.78 | 315,650.05 kg | ₹ 194,029,603.79 | 6.22× | **6.39×** | **57.1 Days** |
| **3-Yr Total**| **1,096** | **47,022.42 kg** | **₹ 28,435,065.99** | **915,694.48 kg** | **₹ 564,501,668.60** | **6.50×** | **6.61×** | **55.2 Days** |

*Note: 2024 is a leap year (366 days). The annualization multiplier $(\times 365 / 366)$ normalizes run-rates consistently.*

---

## 3. Validation of Closing Inventory Valuation (Task 2)

### 3.1 Business Definition & Filter Behavior
- **Metric Name:** `Closing Inventory Valuation`
- **DAX Formula:**
  ```dax
  Closing Inventory Valuation = 
  CALCULATE(
      SUM(fact_inventory_daily[inventory_value]),
      LASTDATE(dim_date[calendar_date])
  )
  ```
- **Filter Semantics:** 
  - Non-additive across time. It evaluates inventory asset value strictly on the final calendar date visible in the current filter context (`LASTDATE`).
  - Fully additive across non-date dimensions (`dim_product[grade_band]`, `sku_code`, `packaging_type`).

### 3.2 SQL Validation & Acceptance Benchmarks
```sql
SELECT 
    snapshot_date, 
    ROUND(SUM(closing_stock_kg), 2) AS closing_stock_kg, 
    ROUND(SUM(inventory_value), 2)    AS closing_valuation_inr
FROM fact_inventory_daily
WHERE snapshot_date IN ('2023-12-31', '2024-12-31', '2025-12-31')
GROUP BY snapshot_date
ORDER BY snapshot_date;
```

**Certified Ground-Truth Acceptance Targets:**
- **As of 2023-12-31:** Closing Stock = **66,151.37 kg** | Closing Valuation = **₹ 39,645,943.65** (~₹ 39.65M)
- **As of 2024-12-31:** Closing Stock = **41,593.88 kg** | Closing Valuation = **₹ 25,810,623.71** (~₹ 25.81M)
- **As of 2025-12-31:** Closing Stock = **55,148.02 kg** | Closing Valuation = **₹ 33,400,950.30** (~₹ 33.40M)
- **Unfiltered / All Years Context (`LASTDATE` = 2025-12-31):** Closing Valuation = **₹ 33,400,950.30** (~₹ 33.40M)

### 3.3 Product Grade Slice Verification (as of 2025-12-31)

| Product Grade Band | Closing Stock (kg) | Closing Valuation (₹) | Share of Stock Value % |
| :--- | :---: | :---: | :---: |
| **Brokens & Splits** | 21,114.44 kg | ₹ 11,647,886.08 | 34.87% |
| **Other (Value-Added / Processed / Scorched)** | 13,947.80 kg | ₹ 7,568,201.80 | 22.66% |
| **Premium Whole** | 8,809.95 kg | ₹ 7,203,160.46 | 21.57% |
| **Economy Whole** | 6,872.77 kg | ₹ 3,979,688.81 | 11.91% |
| **Standard Whole** | 4,403.06 kg | ₹ 3,002,013.15 | 8.99% |
| **Total Closing Position** | **55,148.02 kg** | **₹ 33,400,950.30** | **100.00%** |

*Anti-Pattern Check: Running a naive `SUM(inventory_value)` across all dates yields ₹ 31,164,832,323.15 (₹ 31.16B). The DAX formula's `LASTDATE` guard prevents this distortion.*

---

## 4. Stock Ageing Snapshot Limitations & Bucket Correction (Task 3)

### 4.1 Data Architectural Limitation Disclosed
`fact_stock_age_monthly` contains only **four month-end snapshots**:
1. `2025-09-30` (1 layer | 85.87 kg | ₹ 50,378.21)
2. `2025-10-31` (6 layers | 11,953.10 kg | ₹ 6,870,817.96)
3. `2025-11-30` (26 layers | 52,051.37 kg | ₹ 31,719,973.29)
4. `2025-12-31` (28 layers | 55,148.02 kg | ₹ 33,434,650.84)

> [!CAUTION]
> **No 2023 or 2024 month-end snapshots exist in `fact_stock_age_monthly`.**  
> Visuals attempting to chart a 36-month stock ageing line chart will render blank for 32 months. Dashboards must present this as a **Current Position Snapshot** (as of 2025-12-31) or a 4-month Q4 trend.

### 4.2 Age Bucket Verification: Addressing the "91–120 Days" Category
Inspection of `sql/02_fact_views.sql` and the database records confirms the exact column generation:
```sql
CASE
    WHEN ls.layer_age_days <=  30 THEN '0-30 Days'
    WHEN ls.layer_age_days <=  60 THEN '31-60 Days'
    WHEN ls.layer_age_days <=  90 THEN '61-90 Days'
    WHEN ls.layer_age_days <= 120 THEN '91-120 Days'
    ELSE 'Over 120 Days'
END AS age_bucket
```
- **Database Query Result:** The distinct string values populated in `fact_stock_age_monthly` are:
  1. `'0-30 Days'`
  2. `'31-60 Days'`
  3. `'61-90 Days'`
  4. `'91-120 Days'`
- **Reconciliation with User Prompt:** The raw table produces `'91-120 Days'`. In the actual dataset, exactly 1 layer (`LAY-00000255`, SW320 Scorched Whole, 85.87 kg) falls into the 91–120 day bracket (age = 118 days). No layers exceed 120 days.
- **Reporting Recommendation:** For executive presentation, buckets can be displayed either in the native 4-tier schema or grouped into an `'Over 90 Days'` consolidation:
  $$\text{Over 90 Days} = \text{Bucket('91-120 Days')} + \text{Bucket('Over 120 Days')}$$

### 4.3 Latest Snapshot Ageing Position (as of 2025-12-31)

| Age Bucket | Number of Layers | Remaining Qty (kg) | Valuation Amount (₹) | Quantity Share % | Quality Risk Classification |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **0–30 Days** | 2 | 3,096.65 kg | ₹ 1,714,677.55 | 5.62% | Fresh Lot (Low Moisture) |
| **31–60 Days** | 20 | 40,098.27 kg | ₹ 24,849,155.33 | 72.71% | Normal Commercial Rotation |
| **61–90 Days** | 5 | 11,867.23 kg | ₹ 6,820,439.75 | 21.52% | ⚠️ Aged Stock (Moisture Risk) |
| **91–120 Days** | 1 | 85.87 kg | ₹ 50,378.21 | 0.16% | ⚠️ Delinquent Lot (Repackaging Risk) |
| **Total Closing Stock**| **28** | **55,148.02 kg** | **₹ 33,434,650.84** | **100.00%** | **21.67% Aged > 60 Days** |

- **Quantity Aged > 60 Days:** $11,867.23 + 85.87 = \mathbf{11,953.10\text{ kg}}$
- **Stock Ageing Ratio %:** $\frac{11,953.10}{55,148.02} \times 100 = \mathbf{21.67\%}$ (Breaches the < 8.0% threshold).

### 4.4 Anti-Duplication Rule for FIFO Snapshots
Summing `fact_stock_age_monthly[remaining_qty_kg]` across all dates accumulates **119,238.36 kg** because persistent layers appear in successive monthly snapshots.  
**Mandatory DAX Standard:** All stock ageing measures must wrap evaluation inside `LASTDATE(dim_date[calendar_date])` or filter to a single `month_end_date`.

---

## 5. Audit & Specification of Missing DAX Measures (Task 4)

To support complete implementation of Page 5 (Inventory & Working Capital), the following 8 measures are specified and verified:

### 1. Closing Safety Stock Threshold (kg)
- **Business Definition:** Total minimum buffer required across active SKUs on the evaluated closing date to absorb demand volatility without stockout.
- **DAX Formula:**
  ```dax
  Closing Safety Stock Threshold (kg) = 
  CALCULATE(
      SUM(fact_inventory_daily[safety_stock_kg]),
      LASTDATE(dim_date[calendar_date])
  )
  ```
- **Formatting:** `#,##0.00 "kg"`
- **Certified Result (2025-12-31):** **7,550.00 kg**

### 2. Under Reorder SKU Days
- **Business Definition:** Operational count of SKU-days where physical stock dropped below the designated reorder point, indicating replenishment urgency.
- **DAX Formula:**
  ```dax
  Under Reorder SKU Days = 
  CALCULATE(
      COUNTROWS(fact_inventory_daily),
      fact_inventory_daily[under_reorder_flag] = TRUE()
  )
  ```
- **Formatting:** `#,##0`
- **Certified Results:** 2023 = **283** | 2024 = **232** | 2025 = **294** | Total = **809 SKU-days**

### 3. Daily Closing Stock (kg)
- **Business Definition:** Additive daily physical stock weight for line chart visuals where calendar dates form the primary visual axis.
- **DAX Formula:**
  ```dax
  Daily Closing Stock (kg) = 
  SUM(fact_inventory_daily[closing_stock_kg])
  ```
- **Formatting:** `#,##0.00 "kg"`

### 4. Daily Safety Stock (kg)
- **Business Definition:** Benchmark buffer line plotted alongside daily closing stock on time-series charts to visually identify buffer penetrations.
- **DAX Formula:**
  ```dax
  Daily Safety Stock (kg) = 
  SUM(fact_inventory_daily[safety_stock_kg])
  ```
- **Formatting:** `#,##0.00 "kg"` (Evaluates to 7,550.00 kg across all 14 SKUs)

### 5. FIFO Aged Stock Quantity (kg)
- **Business Definition:** Physical weight of unsold inventory layers in storage for more than 60 days on the selected snapshot date.
- **DAX Formula:**
  ```dax
  FIFO Aged Stock Quantity (kg) = 
  CALCULATE(
      SUM(fact_stock_age_monthly[remaining_qty_kg]),
      fact_stock_age_monthly[is_aged_over_60d] = 1,
      LASTDATE(dim_date[calendar_date])
  )
  ```
- **Formatting:** `#,##0.00 "kg"`
- **Certified Result (2025-12-31):** **11,953.10 kg**

### 6. Quantity by Individual Ageing Bucket (Dynamic & Explicit)
- **Dynamic DAX (Matrix / Stacked Bar on `age_bucket` axis):**
  ```dax
  Stock Age Quantity (kg) = 
  CALCULATE(
      SUM(fact_stock_age_monthly[remaining_qty_kg]),
      LASTDATE(dim_date[calendar_date])
  )
  ```
- **Explicit Measures for Dedicated Cards:**
  - `Stock Age 0-30d (kg)` = `CALCULATE([Stock Age Quantity (kg)], fact_stock_age_monthly[age_bucket] = "0-30 Days")` $\to$ **3,096.65 kg**
  - `Stock Age 31-60d (kg)` = `CALCULATE([Stock Age Quantity (kg)], fact_stock_age_monthly[age_bucket] = "31-60 Days")` $\to$ **40,098.27 kg**
  - `Stock Age 61-90d (kg)` = `CALCULATE([Stock Age Quantity (kg)], fact_stock_age_monthly[age_bucket] = "61-90 Days")` $\to$ **11,867.23 kg**
  - `Stock Age Over 90d (kg)` = `CALCULATE([Stock Age Quantity (kg)], fact_stock_age_monthly[age_bucket] IN {"91-120 Days", "Over 120 Days"})` $\to$ **85.87 kg**

### 7. Unfulfilled Demand (kg)
- **Business Definition:** Total customer order volume unable to be dispatched due to warehouse stockouts.
- **DAX Formula:**
  ```dax
  Unfulfilled Demand Volume (kg) = 
  SUM(fact_unmet_demand[unmet_qty_kg])
  ```
- **Formatting:** `#,##0.00 "kg"`
- **Certified Results:** 2023 = **1,271.89 kg** | 2024 = **2,303.68 kg** | 2025 = **2,779.95 kg** | Total = **6,355.52 kg**

### 8. Lost Opportunity Revenue
- **Business Definition:** Unearned catalog gross revenue (ex-GST) forfeiting during stockouts (`unmet_qty_kg × base_list_price_inr`).
- **DAX Formula:**
  ```dax
  Opportunity Revenue Lost = 
  SUM(fact_unmet_demand[opportunity_revenue_lost])
  ```
- **Formatting:** `₹#,##0.00`
- **Certified Results:** 2023 = **₹ 811,071.00** | 2024 = **₹ 1,773,594.29** | 2025 = **₹ 2,171,636.41** | Total = **₹ 4,756,301.70**

---

## 6. Order Fill Rate Verification & Mathematical Proof (Task 5)

### 6.1 Formula Structure & Zero Double-Counting Proof
- **Formula:**
  $$\text{Order Fill Rate \%} = \frac{\text{Sales Volume Sold (kg)}}{\text{Sales Volume Sold (kg)} + \text{Unmet Demand Volume (kg)}}$$
- **Double-Counting Audit:**
  - `fact_sales_item[quantity_kg]` records actual dispatched volume (915,694.48 kg), including partial-fill orders.
  - `fact_unmet_demand[unmet_qty_kg]` records **only the unfulfilled residual shortage** (6,355.52 kg).
  - Total requested customer demand = $915,694.48 + 6,355.52 = \mathbf{922,050.00\text{ kg}}$.
  - Because `unmet_qty_kg` excludes the fulfilled portion of partial orders (`fulfilled_qty_kg`), no kilogram is counted twice.

### 6.2 Certified SQLite Ground-Truth Validation

```sql
SELECT 
    d.year,
    ROUND(SUM(s.quantity_kg), 2)                                                           AS sales_kg,
    ROUND(SUM(u.unmet_qty_kg), 2)                                                          AS unmet_kg,
    ROUND(SUM(s.quantity_kg) + SUM(u.unmet_qty_kg), 2)                                     AS total_demand_kg,
    ROUND(SUM(s.quantity_kg) / (SUM(s.quantity_kg) + SUM(u.unmet_qty_kg)) * 100, 2)       AS fill_rate_pct
FROM (
    SELECT invoice_date, SUM(quantity_kg) AS quantity_kg FROM fact_sales_item GROUP BY invoice_date
) s
JOIN dim_date d ON s.invoice_date = d.calendar_date
LEFT JOIN (
    SELECT order_date, SUM(unmet_qty_kg) AS unmet_qty_kg FROM fact_unmet_demand GROUP BY order_date
) u ON d.calendar_date = u.order_date
GROUP BY d.year;
```

**Results:**
- **2023:** Sales = `295,218.11 kg` | Unmet = `1,271.89 kg` | Total = `296,490.00 kg` | **Fill Rate = 99.57%** ✅
- **2024:** Sales = `304,826.32 kg` | Unmet = `2,303.68 kg` | Total = `307,130.00 kg` | **Fill Rate = 99.25%** ✅
- **2025:** Sales = `315,650.05 kg` | Unmet = `2,779.95 kg` | Total = `318,430.00 kg` | **Fill Rate = 99.13%** ✅
- **Overall (3-Year):** Sales = `915,694.48 kg` | Unmet = `6,355.52 kg` | Total = `922,050.00 kg` | **Fill Rate = 99.31%** ✅

---

## 7. Remaining Technical Risks & Governance Summary

1. **Denormalized Snapshot Slicing Risk:** If a report author uses `SUM(remaining_qty_kg)` without a `LASTDATE` filter on Page 5, Power BI will sum across all 4 snapshots, exaggerating stock by ~2.16×. The measures specified in Section 5 prevent this by design.
2. **Ageing History Scope:** The 4-month limitation of `fact_stock_age_monthly` must be documented on the dashboard canvas (e.g. card title: *"Closing FIFO Layer Ageing (Q4 2025 Snapshot)"*) to manage stakeholder expectations.
3. **Documentation Harmonization:** `FINAL_QUALITY_AUDIT.md` table line 102 should be recognized as an un-buffered draft estimate superseded by the production queries in `sql/04_kpi_queries.sql` and the authoritative numbers established in this audit report.

---
*Report certified by Senior Inventory Analytics Consultant & Financial Data Auditor.*

