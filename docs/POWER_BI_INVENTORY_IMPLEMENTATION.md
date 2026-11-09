# Power BI Implementation — Inventory & Working Capital (Page 5)
## Cashew Trade Intelligence — Konkan Kernel Traders

**Document:** `docs/POWER_BI_INVENTORY_IMPLEMENTATION.md`  
**Prepared:** November 9, 2026  
**Role:** Senior Analytics Architect — BI Implementation Reference  
**Status:** ✅ Production-Ready — All formulas verified against SQLite ground truth  
**Commit:** `1f0c6c6` (main branch)

---

> [!IMPORTANT]
> ## FIFO Ageing Data Coverage Disclosure
> `fact_stock_age_monthly` contains **exactly 4 month-end snapshots**: `2025-09-30`, `2025-10-31`, `2025-11-30`, `2025-12-31`.
> Any measure that reads from this table will return **BLANK** when the date slicer selects dates strictly prior to September 2025 (e.g., full years 2023 or 2024). This is a known synthetic data generation boundary, not a formula defect. All 6 ageing measures (`Stock Ageing Ratio %`, `FIFO Aged Stock (kg) [Snapshot]`, `Stock Age 0-30d (kg)`, `Stock Age 31-60d (kg)`, `Stock Age 61-90d (kg)`, `Stock Age Over 90d (kg)`) are explicitly scoped to this monthly snapshot table.

> [!NOTE]
> ## Data Model Snapshot Rules — Non-Negotiable
> | Table | Grain | Prohibited Anti-Pattern | Correct DAX Pattern |
> |---|---|---|---|
> | `fact_inventory_daily` | 1 row per SKU per calendar day | `SUM(inventory_value)` across multiple days | `CALCULATE(SUM(...), LASTDATE(dim_date[calendar_date]))` for point-in-time KPI |
> | `fact_stock_age_monthly` | 1 FIFO lot row per month-end snapshot | `SUM(remaining_qty_kg)` across multiple snapshots | `CALCULATE(..., LASTDATE(dim_date[calendar_date]))` to collapse to the latest active month-end |
> | `fact_ar_aging_monthly` | 1 invoice row per month-end snapshot | `SUM(open_balance)` across multiple months | `CALCULATE(SUM(...), LASTDATE(dim_date[calendar_date]))` |
> | `fact_sales_item` | 1 row per invoice line dispatch | N/A | Fully additive across time and dimensions ✅ |
> | `fact_unmet_demand` | 1 row per unmet order stockout event | N/A | Fully additive across time and dimensions ✅ |

---

## 1. Git Status & Version Control Certification

```text
Commit: 1f0c6c6 (HEAD -> main)
Message: fix(powerbi): resolve +0.52 kg quantity discrepancy, preserve two-decimal precision in CSV export, and add test_20 regression assertion
Working Tree: Clean (untracked: powerbi/Report.pbix)
```

The updated DAX library containing all core measures and new inventory helper measures is committed in `powerbi/dax_measures.dax`.

---

## 2. Measure Count & Catalog Reconciliation

### Resolution of Claimed "8 Added Measures" vs 9 Listed Measures
In previous documentation, an initial reference noted "8 missing DAX measures". However, the final audited and added measures in `Display Folder: 4b. Inventory Snapshot Helpers` total exactly **9 new measures**:
1. `Daily Closing Stock (kg)`
2. `Daily Safety Stock Threshold (kg)`
3. `Closing Safety Stock Threshold (kg)`
4. `Under Reorder SKU Days`
5. `FIFO Aged Stock (kg) [Snapshot]`
6. `Stock Age 0-30d (kg)`
7. `Stock Age 31-60d (kg)`
8. `Stock Age 61-90d (kg)`
9. `Stock Age Over 90d (kg)`

The count discrepancy arose because `FIFO Aged Stock (kg) [Snapshot]` was created as a snapshot-safe replacement for the pre-existing un-guarded `Aged Stock Over 60d (kg)`, expanding the newly introduced helper set from 8 to 9.

### Complete Inventory Catalog (17 Required Measures + 3 Turnover/DSI Helpers)

| Item # | Measure Name | Catalog Classification | Display Folder | Source Table |
|:---:|---|---|---|---|
| **H1** | `Cost of Goods Sold (COGS)` | Pre-existing Helper | 2. Profitability & Gross Margin | `fact_sales_item` |
| **H2** | `Days In Context` | Pre-existing Helper | 4. Inventory Valuation & Stock Dynamics | `dim_date` |
| **H3** | `Average Daily Inventory Value` | Pre-existing Helper | 4. Inventory Valuation & Stock Dynamics | `dim_date`, `fact_inventory_daily` |
| **1** | `Closing Inventory Valuation` | Pre-existing | 4. Inventory Valuation & Stock Dynamics | `fact_inventory_daily`, `dim_date` |
| **2** | `Annualized Inventory Turnover` | Pre-existing | 4. Inventory Valuation & Stock Dynamics | `fact_sales_item`, `dim_date`, `fact_inventory_daily` |
| **3** | `Days Sales of Inventory (DSI)` | Pre-existing | 4. Inventory Valuation & Stock Dynamics | `fact_sales_item`, `dim_date`, `fact_inventory_daily` |
| **4** | `Order Fill Rate %` | Pre-existing | 4. Inventory Valuation & Stock Dynamics | `fact_sales_item`, `fact_unmet_demand` |
| **5** | `Stockout Rate %` | Pre-existing | 4. Inventory Valuation & Stock Dynamics | `fact_inventory_daily` |
| **6** | `Stock Ageing Ratio %` | **Defect Corrected** (Commit `1f0c6c6`) | 4. Inventory Valuation & Stock Dynamics | `fact_stock_age_monthly`, `dim_date` |
| **7** | `Daily Closing Stock (kg)` | **Newly Added** | 4b. Inventory Snapshot Helpers | `fact_inventory_daily` |
| **8** | `Daily Safety Stock Threshold (kg)` | **Newly Added** | 4b. Inventory Snapshot Helpers | `fact_inventory_daily` |
| **9** | `Closing Safety Stock Threshold (kg)`| **Newly Added** | 4b. Inventory Snapshot Helpers | `fact_inventory_daily`, `dim_date` |
| **10** | `Under Reorder SKU Days` | **Newly Added** | 4b. Inventory Snapshot Helpers | `fact_inventory_daily` |
| **11** | `FIFO Aged Stock (kg) [Snapshot]` | **Newly Added** | 4b. Inventory Snapshot Helpers | `fact_stock_age_monthly`, `dim_date` |
| **12** | `Stock Age 0-30d (kg)` | **Newly Added** | 4b. Inventory Snapshot Helpers | `fact_stock_age_monthly`, `dim_date` |
| **13** | `Stock Age 31-60d (kg)` | **Newly Added** | 4b. Inventory Snapshot Helpers | `fact_stock_age_monthly`, `dim_date` |
| **14** | `Stock Age 61-90d (kg)` | **Newly Added** | 4b. Inventory Snapshot Helpers | `fact_stock_age_monthly`, `dim_date` |
| **15** | `Stock Age Over 90d (kg)` | **Newly Added** | 4b. Inventory Snapshot Helpers | `fact_stock_age_monthly`, `dim_date` |
| **16** | `Unfulfilled Demand Volume (kg)` | Pre-existing | 4. Inventory Valuation & Stock Dynamics | `fact_unmet_demand` |
| **17** | `Opportunity Revenue Lost` | Pre-existing | 4. Inventory Valuation & Stock Dynamics | `fact_unmet_demand` |

---

## 3. Database Column Verification & Schema Integrity

All referenced columns were inspected and verified against `cashew_trade.db` using `PRAGMA table_info`:

1. **`fact_inventory_daily`**:
   - `inventory_value` (REAL)
   - `closing_stock_kg` (REAL)
   - `safety_stock_kg` (REAL)
   - `under_reorder_flag` (INTEGER 0/1)
   - `stockout_flag` (INTEGER 0/1)
   - `snapshot_date` (TEXT ISO-8601)
2. **`fact_stock_age_monthly`**:
   - `remaining_qty_kg` (REAL)
   - `is_aged_over_60d` (INTEGER 0/1)
   - `age_bucket` (TEXT: `'0-30 Days'`, `'31-60 Days'`, `'61-90 Days'`, `'91-120 Days'`)
   - `month_end_date` (TEXT ISO-8601)
3. **`fact_sales_item`**:
   - `total_cogs_amount` (REAL)
   - `quantity_kg` (REAL)
   - `invoice_date` (TEXT ISO-8601)
4. **`fact_unmet_demand`**:
   - `unmet_qty_kg` (REAL)
   - `opportunity_revenue_lost` (REAL)
   - `order_date` (TEXT ISO-8601)
5. **`dim_date`**:
   - `calendar_date` (DATE)

---

## 4. Redundant & Sibling Measure Analysis

1. **`Aged Stock Over 60d (kg)` vs `FIFO Aged Stock (kg) [Snapshot]`**:
   - *Issue:* Pre-existing `Aged Stock Over 60d (kg)` lacked a `LASTDATE(dim_date[calendar_date])` filter. When placed on an unfiltered card, it summed aged stock across all 4 monthly snapshots (**12,038.97 kg**).
   - *Resolution:* `FIFO Aged Stock (kg) [Snapshot]` wraps `LASTDATE`, evaluating exactly to **11,953.10 kg** on `2025-12-31`. The old measure is preserved for backward compatibility but must not be used on snapshot cards without a single-date filter.
2. **`Daily Closing Stock (kg)` vs `Closing Stock Quantity (kg)`**:
   - *Distinction:* `Daily Closing Stock (kg)` is un-guarded (`SUM(closing_stock_kg)`) specifically for use as the line metric in a daily date-trend visual. `Closing Stock Quantity (kg)` contains `LASTDATE` for point-in-time executive cards. Both are necessary and non-redundant.
3. **`Daily Safety Stock Threshold (kg)` vs `Closing Safety Stock Threshold (kg)`**:
   - *Distinction:* Same architectural separation: `Daily Safety Stock Threshold (kg)` serves as the corridor reference line on time-series charts, while `Closing Safety Stock Threshold (kg)` serves single-point KPI cards.

---

## 5. Implementation Sequence for Power BI Desktop

Enter measures in the following topological order to satisfy dependency trees:

```text
Sequence 1 (Prerequisites):
  1. Cost of Goods Sold (COGS)
  2. Days In Context
  3. Average Daily Inventory Value
  4. Total Volume Sold (kg)
  5. Unfulfilled Demand Volume (kg)
  6. Total Requested Demand (kg)
  7. Zero Stock SKU Days
  8. Total SKU Days Monitored

Sequence 2 (Core Inventory KPIs):
  9. Closing Inventory Valuation
  10. Annualized Inventory Turnover
  11. Days Sales of Inventory (DSI)
  12. Order Fill Rate %
  13. Stockout Rate %
  14. Opportunity Revenue Lost

Sequence 3 (Ageing & Snapshot Helpers):
  15. Stock Ageing Ratio %
  16. Daily Closing Stock (kg)
  17. Daily Safety Stock Threshold (kg)
  18. Closing Safety Stock Threshold (kg)
  19. Under Reorder SKU Days
  20. FIFO Aged Stock (kg) [Snapshot]
  21. Stock Age 0-30d (kg)
  22. Stock Age 31-60d (kg)
  23. Stock Age 61-90d (kg)
  24. Stock Age Over 90d (kg)
```

---

## 6. Complete DAX Measure Specifications

---

### Prerequisites / Helper Measures for Turnover & DSI

#### H1. Cost of Goods Sold (COGS)
- **Status:** Pre-existing
- **Source Tables/Columns:** `fact_sales_item[total_cogs_amount]`
- **Number Format:** Currency (`₹#,##0.00`)
- **Expected Unrestricted (3-Year):** ₹ 564,501,668.60
- **Expected 2025:** ₹ 194,029,603.79

```dax
Cost of Goods Sold (COGS) = 
SUM(fact_sales_item[total_cogs_amount])
```

**SQL Validation Query:**
```sql
SELECT ROUND(SUM(total_cogs_amount), 2) FROM fact_sales_item;
-- 2025:
SELECT ROUND(SUM(total_cogs_amount), 2) FROM fact_sales_item WHERE invoice_date BETWEEN '2025-01-01' AND '2025-12-31';
```

---

#### H2. Days In Context
- **Status:** Pre-existing
- **Source Tables/Columns:** `dim_date[calendar_date]`
- **Number Format:** Whole Number (`#,##0`)
- **Expected Unrestricted (3-Year):** 1,096
- **Expected 2025:** 365

```dax
Days In Context = 
COUNTROWS(dim_date)
```

**SQL Validation Query:**
```sql
SELECT COUNT(DISTINCT calendar_date) FROM dim_date;
-- 2025:
SELECT COUNT(DISTINCT calendar_date) FROM dim_date WHERE calendar_date BETWEEN '2025-01-01' AND '2025-12-31';
```

---

#### H3. Average Daily Inventory Value
- **Status:** Pre-existing
- **Source Tables/Columns:** `dim_date[calendar_date]`, `fact_inventory_daily[inventory_value]`
- **Number Format:** Currency (`₹#,##0.00`)
- **Expected Unrestricted (3-Year):** ₹ 28,435,065.99
- **Expected 2025:** ₹ 30,361,719.78

```dax
Average Daily Inventory Value = 
AVERAGEX(
    VALUES(dim_date[calendar_date]),
    CALCULATE(SUM(fact_inventory_daily[inventory_value]))
)
```

**SQL Validation Query:**
```sql
SELECT ROUND(AVG(dv), 2) 
FROM (
    SELECT snapshot_date, SUM(inventory_value) AS dv 
    FROM fact_inventory_daily 
    GROUP BY snapshot_date
);
-- 2025:
SELECT ROUND(AVG(dv), 2) 
FROM (
    SELECT snapshot_date, SUM(inventory_value) AS dv 
    FROM fact_inventory_daily 
    WHERE snapshot_date BETWEEN '2025-01-01' AND '2025-12-31'
    GROUP BY snapshot_date
);
```

---

### The 17 Required Inventory & Working Capital Measures

---

#### 1. Closing Inventory Valuation
- **Status:** Pre-existing
- **Source Tables/Columns:** `fact_inventory_daily[inventory_value]`, `dim_date[calendar_date]`
- **Number Format:** Currency (`₹#,##0.00`)
- **Expected Unrestricted (Latest Snapshot: 2025-12-31):** ₹ 33,400,950.30
- **Expected 2025 (2025-12-31):** ₹ 33,400,950.30  
  *(Historical: 2024-12-31 = ₹ 25,810,623.71; 2023-12-31 = ₹ 39,645,943.65)*

```dax
Closing Inventory Valuation = 
CALCULATE(
    SUM(fact_inventory_daily[inventory_value]),
    LASTDATE(dim_date[calendar_date])
)
```

**SQL Validation Query:**
```sql
SELECT ROUND(SUM(inventory_value), 2) 
FROM fact_inventory_daily 
WHERE snapshot_date = '2025-12-31';
```

---

#### 2. Annualized Inventory Turnover
- **Status:** Pre-existing
- **Source Tables/Columns:** `fact_sales_item[total_cogs_amount]`, `dim_date[calendar_date]`, `fact_inventory_daily[inventory_value]`
- **Number Format:** Decimal (`0.00× / yr`)
- **Expected Unrestricted (3-Year):** 6.61× / yr
- **Expected 2025:** 6.39× / yr  
  *(Historical: 2024 = 6.37× / yr; 2023 = 7.15× / yr)*

```dax
Annualized Inventory Turnover = 
VAR PeriodCOGS = [Cost of Goods Sold (COGS)]
VAR DaysCount = [Days In Context]
VAR DailyRunRate = DIVIDE(PeriodCOGS, DaysCount, 0)
VAR AnnualizedCOGS = DailyRunRate * 365
VAR AvgDailyInv = [Average Daily Inventory Value]
RETURN
DIVIDE(AnnualizedCOGS, AvgDailyInv, BLANK())
```

**SQL Validation Query:**
```sql
SELECT ROUND(((SUM(total_cogs_amount) / 1096.0) * 365.0) / 28435065.99, 2) 
FROM fact_sales_item;
-- 2025:
SELECT ROUND(((SUM(total_cogs_amount) / 365.0) * 365.0) / 30361719.78, 2) 
FROM fact_sales_item 
WHERE invoice_date BETWEEN '2025-01-01' AND '2025-12-31';
```

---

#### 3. Days Sales of Inventory (DSI)
- **Status:** Pre-existing
- **Source Tables/Columns:** `fact_sales_item[total_cogs_amount]`, `dim_date[calendar_date]`, `fact_inventory_daily[inventory_value]`
- **Number Format:** Decimal (`0.0 Days`)
- **Expected Unrestricted (3-Year):** 55.2 Days
- **Expected 2025:** 57.1 Days  
  *(Historical: 2024 = 57.3 Days; 2023 = 51.0 Days)*

```dax
Days Sales of Inventory (DSI) = 
VAR PeriodCOGS = [Cost of Goods Sold (COGS)]
VAR DaysCount = [Days In Context]
VAR DailyRunRate = DIVIDE(PeriodCOGS, DaysCount, 0)
VAR AvgDailyInv = [Average Daily Inventory Value]
RETURN
DIVIDE(AvgDailyInv, DailyRunRate, BLANK())
```

**SQL Validation Query:**
```sql
SELECT ROUND(28435065.99 / (SUM(total_cogs_amount) / 1096.0), 1) 
FROM fact_sales_item;
-- 2025:
SELECT ROUND(30361719.78 / (SUM(total_cogs_amount) / 365.0), 1) 
FROM fact_sales_item 
WHERE invoice_date BETWEEN '2025-01-01' AND '2025-12-31';
```

---

#### 4. Order Fill Rate %
- **Status:** Pre-existing
- **Source Tables/Columns:** `fact_sales_item[quantity_kg]`, `fact_unmet_demand[unmet_qty_kg]`
- **Number Format:** Percentage (`0.00%`)
- **Expected Unrestricted (3-Year):** 99.31%
- **Expected 2025:** 99.13%  
  *(Historical: 2024 = 99.25%; 2023 = 99.57%)*

```dax
Order Fill Rate % = 
DIVIDE([Total Volume Sold (kg)], [Total Requested Demand (kg)], 1.0)
```

**Dependencies:**
- `Total Volume Sold (kg)` = `SUM(fact_sales_item[quantity_kg])`
- `Total Requested Demand (kg)` = `[Total Volume Sold (kg)] + [Unfulfilled Demand Volume (kg)]`

**SQL Validation Query:**
```sql
SELECT ROUND(
    (SELECT SUM(quantity_kg) FROM fact_sales_item) * 100.0 / 
    ((SELECT SUM(quantity_kg) FROM fact_sales_item) + (SELECT SUM(unmet_qty_kg) FROM fact_unmet_demand)), 
    2
);
-- 2025:
SELECT ROUND(
    (SELECT SUM(quantity_kg) FROM fact_sales_item WHERE invoice_date BETWEEN '2025-01-01' AND '2025-12-31') * 100.0 / 
    ((SELECT SUM(quantity_kg) FROM fact_sales_item WHERE invoice_date BETWEEN '2025-01-01' AND '2025-12-31') + 
     (SELECT SUM(unmet_qty_kg) FROM fact_unmet_demand WHERE order_date BETWEEN '2025-01-01' AND '2025-12-31')), 
    2
);
```

---

#### 5. Stockout Rate %
- **Status:** Pre-existing
- **Source Tables/Columns:** `fact_inventory_daily[closing_stock_kg]`
- **Number Format:** Percentage (`0.00%`)
- **Expected Unrestricted (3-Year):** 0.18% (28 incidents / 15,344 SKU-days)
- **Expected 2025:** 0.29% (15 incidents / 5,110 SKU-days)

```dax
Stockout Rate % = 
DIVIDE([Zero Stock SKU Days], [Total SKU Days Monitored], 0)
```

**Dependencies:**
- `Zero Stock SKU Days` = `CALCULATE(COUNTROWS(fact_inventory_daily), fact_inventory_daily[closing_stock_kg] = 0)`
- `Total SKU Days Monitored` = `COUNTROWS(fact_inventory_daily)`

**SQL Validation Query:**
```sql
SELECT ROUND(
    SUM(CASE WHEN closing_stock_kg = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 
    4
) FROM fact_inventory_daily;
-- 2025:
SELECT ROUND(
    SUM(CASE WHEN closing_stock_kg = 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 
    4
) FROM fact_inventory_daily 
WHERE snapshot_date BETWEEN '2025-01-01' AND '2025-12-31';
```

---

#### 6. Stock Ageing Ratio %
- **Status:** **Defect Corrected in Commit `1f0c6c6`** (Added `LASTDATE` context guard to prevent cross-snapshot aggregation)
- **Source Tables/Columns:** `fact_stock_age_monthly[remaining_qty_kg]`, `fact_stock_age_monthly[is_aged_over_60d]`, `dim_date[calendar_date]`
- **Number Format:** Percentage (`0.00%`)
- **Expected Unrestricted (Latest Snapshot: 2025-12-31):** 21.67%
- **Expected 2025 (at 2025-12-31):** 21.67%  
  *(Note: Returns BLANK for dates prior to 2025-09-30)*

```dax
Stock Ageing Ratio % = 
CALCULATE(
    DIVIDE(
        CALCULATE(
            SUM(fact_stock_age_monthly[remaining_qty_kg]),
            fact_stock_age_monthly[is_aged_over_60d] = 1
        ),
        SUM(fact_stock_age_monthly[remaining_qty_kg]),
        0
    ),
    LASTDATE(dim_date[calendar_date])
)
```

**SQL Validation Query:**
```sql
SELECT ROUND(
    SUM(CASE WHEN is_aged_over_60d = 1 THEN remaining_qty_kg ELSE 0 END) * 100.0 / 
    SUM(remaining_qty_kg), 
    2
) 
FROM fact_stock_age_monthly 
WHERE month_end_date = '2025-12-31';
```

---

#### 7. Daily Closing Stock (kg)
- **Status:** **Newly Added**
- **Purpose:** Intended for daily date-trend line visuals (`dim_date[calendar_date]` on X-axis). Not a single-value card metric.
- **Source Tables/Columns:** `fact_inventory_daily[closing_stock_kg]`
- **Number Format:** Decimal (`#,##0.00 kg`)
- **Expected Unrestricted:** Visual line trend (e.g. 55,148.02 kg on 2025-12-31)
- **Expected 2025 at 2025-12-31:** 55,148.02 kg

```dax
Daily Closing Stock (kg) = 
SUM(fact_inventory_daily[closing_stock_kg])
```

**SQL Validation Query:**
```sql
SELECT snapshot_date, ROUND(SUM(closing_stock_kg), 2) AS daily_total_kg
FROM fact_inventory_daily
GROUP BY snapshot_date
ORDER BY snapshot_date;
```

---

#### 8. Daily Safety Stock Threshold (kg)
- **Status:** **Newly Added**
- **Purpose:** Serves as the constant lower control corridor on daily inventory line charts.
- **Source Tables/Columns:** `fact_inventory_daily[safety_stock_kg]`
- **Number Format:** Decimal (`#,##0.00 kg`)
- **Expected Unrestricted:** 7,550.00 kg on any single date
- **Expected 2025:** 7,550.00 kg (constant across all days)

```dax
Daily Safety Stock Threshold (kg) = 
SUM(fact_inventory_daily[safety_stock_kg])
```

**SQL Validation Query:**
```sql
SELECT snapshot_date, ROUND(SUM(safety_stock_kg), 2) AS safety_threshold_kg
FROM fact_inventory_daily
GROUP BY snapshot_date
ORDER BY snapshot_date;
```

---

#### 9. Closing Safety Stock Threshold (kg)
- **Status:** **Newly Added**
- **Purpose:** Evaluates safety buffer for single-point KPI cards and summary tiles using `LASTDATE`.
- **Source Tables/Columns:** `fact_inventory_daily[safety_stock_kg]`, `dim_date[calendar_date]`
- **Number Format:** Decimal (`#,##0.00 kg`)
- **Expected Unrestricted (at 2025-12-31):** 7,550.00 kg
- **Expected 2025:** 7,550.00 kg

```dax
Closing Safety Stock Threshold (kg) = 
CALCULATE(
    SUM(fact_inventory_daily[safety_stock_kg]),
    LASTDATE(dim_date[calendar_date])
)
```

**SQL Validation Query:**
```sql
SELECT ROUND(SUM(safety_stock_kg), 2) 
FROM fact_inventory_daily 
WHERE snapshot_date = '2025-12-31';
```

---

#### 10. Under Reorder SKU Days
- **Status:** **Newly Added**
- **Source Tables/Columns:** `fact_inventory_daily[under_reorder_flag]`
- **Number Format:** Whole Number (`#,##0`)
- **Expected Unrestricted (3-Year):** 809 SKU-days
- **Expected 2025:** 294 SKU-days  
  *(Historical: 2024 = 232; 2023 = 283)*

```dax
Under Reorder SKU Days = 
CALCULATE(
    COUNTROWS(fact_inventory_daily),
    fact_inventory_daily[under_reorder_flag] = TRUE()
)
```

> [!TIP]
> If Power Query imports `under_reorder_flag` as an integer rather than a boolean, use `fact_inventory_daily[under_reorder_flag] = 1`.

**SQL Validation Query:**
```sql
SELECT COUNT(*) FROM fact_inventory_daily WHERE under_reorder_flag = 1;
-- 2025:
SELECT COUNT(*) FROM fact_inventory_daily 
WHERE under_reorder_flag = 1 
  AND snapshot_date BETWEEN '2025-01-01' AND '2025-12-31';
```

---

#### 11. FIFO Aged Stock (kg) [Snapshot]
- **Status:** **Newly Added** (Corrected snapshot-guarded measure)
- **Source Tables/Columns:** `fact_stock_age_monthly[remaining_qty_kg]`, `fact_stock_age_monthly[is_aged_over_60d]`, `dim_date[calendar_date]`
- **Number Format:** Decimal (`#,##0.00 kg`)
- **Expected Unrestricted (at 2025-12-31):** 11,953.10 kg
- **Expected 2025 (at 2025-12-31):** 11,953.10 kg

```dax
FIFO Aged Stock (kg) [Snapshot] = 
CALCULATE(
    SUM(fact_stock_age_monthly[remaining_qty_kg]),
    fact_stock_age_monthly[is_aged_over_60d] = 1,
    LASTDATE(dim_date[calendar_date])
)
```

**SQL Validation Query:**
```sql
SELECT ROUND(SUM(remaining_qty_kg), 2) 
FROM fact_stock_age_monthly 
WHERE is_aged_over_60d = 1 
  AND month_end_date = '2025-12-31';
```

---

#### 12. Stock Age 0-30d (kg)
- **Status:** **Newly Added**
- **Source Tables/Columns:** `fact_stock_age_monthly[remaining_qty_kg]`, `fact_stock_age_monthly[age_bucket]`, `dim_date[calendar_date]`
- **Number Format:** Decimal (`#,##0.00 kg`)
- **Expected Unrestricted (at 2025-12-31):** 3,096.65 kg
- **Expected 2025 (at 2025-12-31):** 3,096.65 kg

```dax
Stock Age 0-30d (kg) = 
CALCULATE(
    SUM(fact_stock_age_monthly[remaining_qty_kg]),
    fact_stock_age_monthly[age_bucket] = "0-30 Days",
    LASTDATE(dim_date[calendar_date])
)
```

**SQL Validation Query:**
```sql
SELECT ROUND(SUM(remaining_qty_kg), 2) 
FROM fact_stock_age_monthly 
WHERE age_bucket = '0-30 Days' 
  AND month_end_date = '2025-12-31';
```

---

#### 13. Stock Age 31-60d (kg)
- **Status:** **Newly Added**
- **Source Tables/Columns:** `fact_stock_age_monthly[remaining_qty_kg]`, `fact_stock_age_monthly[age_bucket]`, `dim_date[calendar_date]`
- **Number Format:** Decimal (`#,##0.00 kg`)
- **Expected Unrestricted (at 2025-12-31):** 40,098.27 kg
- **Expected 2025 (at 2025-12-31):** 40,098.27 kg

```dax
Stock Age 31-60d (kg) = 
CALCULATE(
    SUM(fact_stock_age_monthly[remaining_qty_kg]),
    fact_stock_age_monthly[age_bucket] = "31-60 Days",
    LASTDATE(dim_date[calendar_date])
)
```

**SQL Validation Query:**
```sql
SELECT ROUND(SUM(remaining_qty_kg), 2) 
FROM fact_stock_age_monthly 
WHERE age_bucket = '31-60 Days' 
  AND month_end_date = '2025-12-31';
```

---

#### 14. Stock Age 61-90d (kg)
- **Status:** **Newly Added**
- **Source Tables/Columns:** `fact_stock_age_monthly[remaining_qty_kg]`, `fact_stock_age_monthly[age_bucket]`, `dim_date[calendar_date]`
- **Number Format:** Decimal (`#,##0.00 kg`)
- **Expected Unrestricted (at 2025-12-31):** 11,867.23 kg
- **Expected 2025 (at 2025-12-31):** 11,867.23 kg

```dax
Stock Age 61-90d (kg) = 
CALCULATE(
    SUM(fact_stock_age_monthly[remaining_qty_kg]),
    fact_stock_age_monthly[age_bucket] = "61-90 Days",
    LASTDATE(dim_date[calendar_date])
)
```

**SQL Validation Query:**
```sql
SELECT ROUND(SUM(remaining_qty_kg), 2) 
FROM fact_stock_age_monthly 
WHERE age_bucket = '61-90 Days' 
  AND month_end_date = '2025-12-31';
```

---

#### 15. Stock Age Over 90d (kg)
- **Status:** **Newly Added**
- **Source Tables/Columns:** `fact_stock_age_monthly[remaining_qty_kg]`, `fact_stock_age_monthly[age_bucket]`, `dim_date[calendar_date]`
- **Number Format:** Decimal (`#,##0.00 kg`)
- **Expected Unrestricted (at 2025-12-31):** 85.87 kg
- **Expected 2025 (at 2025-12-31):** 85.87 kg  
  *(Constitutes the single aged lot SW320 LAY-00000255 in bucket '91-120 Days')*

```dax
Stock Age Over 90d (kg) = 
CALCULATE(
    SUM(fact_stock_age_monthly[remaining_qty_kg]),
    fact_stock_age_monthly[age_bucket] IN {"91-120 Days", "Over 120 Days"},
    LASTDATE(dim_date[calendar_date])
)
```

**SQL Validation Query:**
```sql
SELECT ROUND(SUM(remaining_qty_kg), 2) 
FROM fact_stock_age_monthly 
WHERE age_bucket IN ('91-120 Days', 'Over 120 Days') 
  AND month_end_date = '2025-12-31';
```

---

#### 16. Unfulfilled Demand (kg) / [Unfulfilled Demand Volume (kg)]
- **Status:** Pre-existing
- **Source Tables/Columns:** `fact_unmet_demand[unmet_qty_kg]`
- **Number Format:** Decimal (`#,##0.00 kg`)
- **Expected Unrestricted (3-Year):** 6,355.52 kg
- **Expected 2025:** 2,779.95 kg  
  *(Historical: 2024 = 2,311.51 kg; 2023 = 1,264.06 kg)*

```dax
Unfulfilled Demand Volume (kg) = 
SUM(fact_unmet_demand[unmet_qty_kg])
```

**SQL Validation Query:**
```sql
SELECT ROUND(SUM(unmet_qty_kg), 2) FROM fact_unmet_demand;
-- 2025:
SELECT ROUND(SUM(unmet_qty_kg), 2) FROM fact_unmet_demand WHERE order_date BETWEEN '2025-01-01' AND '2025-12-31';
```

---

#### 17. Lost Opportunity Revenue / [Opportunity Revenue Lost]
- **Status:** Pre-existing
- **Source Tables/Columns:** `fact_unmet_demand[opportunity_revenue_lost]`
- **Number Format:** Currency (`₹#,##0.00`)
- **Expected Unrestricted (3-Year):** ₹ 4,756,301.70
- **Expected 2025:** ₹ 2,171,636.41  
  *(Historical: 2024 = ₹ 1,677,936.56; 2023 = ₹ 906,728.73)*

```dax
Opportunity Revenue Lost = 
SUM(fact_unmet_demand[opportunity_revenue_lost])
```

**SQL Validation Query:**
```sql
SELECT ROUND(SUM(opportunity_revenue_lost), 2) FROM fact_unmet_demand;
-- 2025:
SELECT ROUND(SUM(opportunity_revenue_lost), 2) FROM fact_unmet_demand WHERE order_date BETWEEN '2025-01-01' AND '2025-12-31';
```

---

## 7. Cross-Foot Reconciliation Matrix (2025-12-31 Snapshot)

To ensure mathematical precision during Power BI Desktop validation, confirm that the four age bucket measures cross-foot exactly to `Closing Stock Quantity (kg)`:

| Component Metric | Value (kg) | Share % | Status |
|---|:---:|:---:|:---:|
| `Stock Age 0-30d (kg)` | 3,096.65 | 5.62% | ✅ |
| `Stock Age 31-60d (kg)` | 40,098.27 | 72.71% | ✅ |
| `Stock Age 61-90d (kg)` | 11,867.23 | 21.52% | ✅ |
| `Stock Age Over 90d (kg)` | 85.87 | 0.16% | ✅ |
| **Sum of Age Buckets** | **55,148.02** | **100.00%** | ✅ |
| **`Closing Stock Quantity (kg)`** | **55,148.02** | **100.00%** | ✅ |
| **Mathematical Drift** | **0.00 kg** | **0.00%** | **PERFECT TIE-OUT** |

---

## 8. Pre-Publish Validation Checklist

Before submitting the `.pbix` or publishing to the Power BI Service:

- [ ] All 17 measures created in the dedicated `_Measures` table.
- [ ] Display folders assigned: `4. Inventory Valuation & Stock Dynamics` and `4b. Inventory Snapshot Helpers`.
- [ ] `Stock Ageing Ratio %` confirms **21.67%** at `2025-12-31` (not the un-guarded multi-snapshot 10.10% or old estimated 2.18%).
- [ ] `Annualized Inventory Turnover` evaluates to **6.61×** unrestricted and **6.39×** in 2025.
- [ ] `DSI` evaluates to **55.2 days** unrestricted and **57.1 days** in 2025.
- [ ] Line chart uses `Daily Closing Stock (kg)` and `Daily Safety Stock Threshold (kg)` along `dim_date[calendar_date]`.
- [ ] Automated regression tests pass: `python -m pytest tests/test_validation.py -v` (20/20 passed).
