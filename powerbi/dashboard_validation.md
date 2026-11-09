# POWER BI DASHBOARD VALIDATION & SQL RECONCILIATION
## Cashew Trade Intelligence — Konkan Kernel Traders
**Ground-Truth SQL Validation Queries, Measure Cross-Footing & Audit Verification**

---

> [!IMPORTANT]
> ### ⚠️ ZERO DUMMY FIGURES POLICY & VALIDATION STATUS DISCLOSURE
> All expected target values in this document are derived directly from the certified SQLite database (`data/database/cashew_trade.db`) and verified against the star schema export (`data/powerbi_export/`).
>
> **Strict Distinction of Validation Stages:**
> - **Level 1 — SQL Ground-Truth Calculations (COMPLETED & CERTIFIED):** All queries in this document have been executed directly against SQLite, establishing the mathematical ground truth to the exact penny.
> - **Level 2 — DAX Formula Specification & Logic Review (COMPLETED & AUDITED):** All 19 KPI measures in `powerbi/dax_measures.dax` have undergone static code analysis, safe-division verification (`DIVIDE(..., ..., 0)`), and column-mapping audits.
> - **Level 3 — Actual DAX Runtime Execution in Power BI Desktop (PENDING AUTHORING):** Binary `.pbix` execution occurs when the BI practitioner opens Power BI Desktop and ingests the model. The outputs below represent the **Expected Acceptance Targets**.
> - **Level 4 — Visual-Level Validation Under Slicers & Filters (PENDING REPORT ASSEMBLY):** Sliced behavior across canvas pages will be confirmed during manual visual testing against the pre-calculated SQL benchmarks below.

---

## 1. Enterprise Top-Line Validation (Unfiltered 3-Year Baseline)

These baseline figures represent the un-sliced enterprise totals across all 3 years (2023-01-01 to 2025-12-31):

| Measure Name | Power BI DAX Expression | SQLite Validation Query | Ground-Truth Output | Verification Status |
| :--- | :--- | :--- | :---: | :---: |
| **Net Sales Revenue** | `SUM(fact_sales_item[net_taxable_amount])` | `SELECT ROUND(SUM(net_taxable_amount), 2) FROM fact_sales_item;` | **₹ 647,213,951.94** | SQL Ground Truth Certified |
| **Gross Billed Sales** | `SUM(gross_amount) + SUM(gst_amount)` | `SELECT ROUND(SUM(gross_amount + gst_amount), 2) FROM fact_sales_item;` | **₹ 694,225,505.72** | SQL Ground Truth Certified |
| **Total Trade Discounts** | `SUM(fact_sales_item[discount_amount])` | `SELECT ROUND(SUM(discount_amount), 2) FROM fact_sales_item;` | **₹ 13,953,196.36** | SQL Ground Truth Certified |
| **Effective Discount %** | `DIVIDE([Total Trade Discounts], SUM(gross_amount), 0)`| `SELECT ROUND(SUM(discount_amount) / SUM(gross_amount) * 100, 2) FROM fact_sales_item;` | **2.11%** | SQL Ground Truth Certified |
| **Total Volume Sold (kg)**| `SUM(fact_sales_item[quantity_kg])` | `SELECT ROUND(SUM(quantity_kg), 2) FROM fact_sales_item;` | **915,694.48 kg** | SQL Ground Truth Certified |
| **Total Volume Sold (MT)**| `DIVIDE([Total Volume Sold (kg)], 1000, 0)` | `SELECT ROUND(SUM(quantity_kg) / 1000.0, 5) FROM fact_sales_item;` | **915.69448 MT** | SQL Ground Truth Certified |
| **Distinct Invoices** | `DISTINCTCOUNT(fact_sales_item[invoice_id])` | `SELECT COUNT(DISTINCT invoice_id) FROM fact_sales_item;` | **3,095** | SQL Ground Truth Certified |
| **Active Customers** | `DISTINCTCOUNT(fact_sales_item[customer_id])` | `SELECT COUNT(DISTINCT customer_id) FROM fact_sales_item;` | **85** | SQL Ground Truth Certified |
| **Average Selling Price** | `DIVIDE([Net Sales Revenue], [Total Volume (kg)], 0)` | `SELECT ROUND(SUM(net_taxable_amount) / SUM(quantity_kg), 2) FROM fact_sales_item;` | **₹ 706.80 / kg** | SQL Ground Truth Certified |
| **Average Order Value** | `DIVIDE([Net Sales Revenue], [Distinct Invoices], 0)` | `SELECT ROUND(SUM(net_taxable_amount) / COUNT(DISTINCT invoice_id), 2) FROM fact_sales_item;` | **₹ 209,115.98** | SQL Ground Truth Certified |
| **Cost of Goods Sold** | `SUM(fact_sales_item[total_cogs_amount])` | `SELECT ROUND(SUM(total_cogs_amount), 2) FROM fact_sales_item;` | **₹ 564,501,668.60** | SQL Ground Truth Certified |
| **Gross Profit Amount** | `[Net Sales Revenue] - [COGS]` | `SELECT ROUND(SUM(line_gross_profit), 2) FROM fact_sales_item;` | **₹ 82,712,283.34** | SQL Ground Truth Certified |
| **Blended Gross Margin %**| `DIVIDE([Gross Profit Amount], [Net Revenue], 0)` | `SELECT ROUND(SUM(line_gross_profit) / SUM(net_taxable_amount) * 100, 2) FROM fact_sales_item;` | **12.78%** | SQL Ground Truth Certified |
| **Gross Profit per kg** | `DIVIDE([Gross Profit Amount], [Volume kg], 0)` | `SELECT ROUND(SUM(line_gross_profit) / SUM(quantity_kg), 2) FROM fact_sales_item;` | **₹ 90.33 / kg** | SQL Ground Truth Certified |

### 1.1 Quantity Precision Audit: Investigating the +0.52 kg Discrepancy
- **Certified Ground Truth:**
  - SQLite: `SELECT SUM(quantity_kg) FROM fact_sales_item;` $\to$ **`915,694.48 kg`** (`915.69448 MT`).
  - Pandas reading `data/powerbi_export/fact_sales_item.csv`: **`915,694.48 kg`**.
- **Root Cause of Power BI Reporting 915,695.00 kg:**
  - In `fact_sales_item`, 5,874 of the 5,886 rows have integer order weights. Exactly **12 rows** carry fractional decimals due to partial fulfillment during stockout events (e.g. 161.83 kg, 126.98 kg, 102.85 kg, summing to **2,144.48 kg**).
  - The first fractional row appears at row 1,166 (`SINVI-00001166`). Because Power Query's automatic type detection inspects only the first 1,000 rows, it samples exclusively whole numbers and auto-generates `{"quantity_kg", Int64.Type}` (**Whole Number**).
  - When coerced to `Int64`, Power Query rounds the 12 fractional rows to the nearest integer (summing to **2,145.00 kg**), introducing an exact **+0.52 kg rounding distortion** (`915,694.48 + 0.52 = 915,695.00 kg`).
- **Remediation & Acceptance Criteria:**
  - Re-exported `fact_sales_item.csv` with explicit two-decimal formatting (`%.2f`).
  - In Power BI Desktop / Power Query, `quantity_kg` must be set to **`Decimal Number`** (`type number`).
  - Expected runtime value: **`915,694.48 kg`** / **`915.69448 MT`** (verified in `tests/test_validation.py::test_20_sales_quantity_precision`).

---

## 2. Annual P&L Slice Validation (Year-Level Slicers)

Validates visual outputs when slicing by `dim_date[year]`:

```sql
SELECT 
    d.year,
    COUNT(DISTINCT f.invoice_id)                                         AS distinct_invoices,
    ROUND(SUM(f.quantity_kg) / 1000.0, 2)                                 AS volume_mt,
    ROUND(SUM(f.net_taxable_amount), 2)                                  AS net_revenue_inr,
    ROUND(SUM(f.total_cogs_amount), 2)                                   AS cogs_inr,
    ROUND(SUM(f.line_gross_profit), 2)                                   AS gross_profit_inr,
    ROUND(SUM(f.line_gross_profit) / SUM(f.net_taxable_amount) * 100, 2) AS gross_margin_pct,
    ROUND(SUM(f.net_taxable_amount) / SUM(f.quantity_kg), 2)             AS asp_per_kg
FROM fact_sales_item f
JOIN dim_date d ON f.invoice_date = d.calendar_date
GROUP BY d.year
ORDER BY d.year;
```

### Certified Annual P&L Output Table:
| Year | Invoices | Volume Sold (MT) | Net Revenue (₹) | COGS (₹) | Gross Profit (₹) | Margin % | Realized ASP (₹/kg) | Governance Benchmark Status |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **2023** | 1,009 | 295.22 MT | ₹ 209,321,133.85 | ₹ 181,792,628.79 | ₹ 27,528,505.06 | **13.15%** | ₹ 709.04 | ✅ In Planning Band (₹180M–₹220M) |
| **2024** | 1,039 | 304.83 MT | ₹ 215,287,756.29 | ₹ 188,679,436.02 | ₹ 26,608,320.27 | **12.36%** | ₹ 706.26 | ✅ In Planning Band (₹180M–₹220M) |
| **2025** | 1,047 | 315.65 MT | ₹ 222,605,061.80 | ₹ 194,029,603.79 | ₹ 28,575,458.01 | **12.84%** | ₹ 705.23 | ℹ️ **Above Planning Range** (+1.2% over ₹220M) |
| **Total**| **3,095** | **915.69 MT** | **₹ 647,213,951.94** | **₹ 564,501,668.60** | **₹ 82,712,283.34** | **12.78%** | **₹ 706.80** | ✅ **3-Year Commercial Stability** |

---

## 3. Customer Trade Channel Slice Validation

Validates Page 2 channel decomposition matrix and donut chart:

```sql
SELECT 
    customer_channel,
    COUNT(DISTINCT invoice_id)                                         AS distinct_invoices,
    ROUND(SUM(quantity_kg) / 1000.0, 2)                                 AS volume_mt,
    ROUND(SUM(net_taxable_amount), 2)                                  AS net_revenue_inr,
    ROUND(SUM(line_gross_profit), 2)                                   AS gross_profit_inr,
    ROUND(SUM(line_gross_profit) / SUM(net_taxable_amount) * 100, 2)   AS gross_margin_pct,
    ROUND(SUM(net_taxable_amount) / SUM(quantity_kg), 2)               AS asp_per_kg
FROM fact_sales_item
GROUP BY customer_channel
ORDER BY net_revenue_inr DESC;
```

### Certified Channel Output Table:
| Customer Channel | Invoices | Volume (MT) | Net Revenue (₹) | Gross Profit (₹) | Margin % | ASP (₹/kg) | Revenue Share % |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Wholesale & APMC Stockists** | 603 | 352.27 MT | ₹ 272,195,219.11 | ₹ 37,563,225.85 | **13.80%** | ₹ 772.69 | **42.06%** |
| **Sweet & Bakery Chains** | 1,333 | 342.56 MT | ₹ 231,039,140.88 | ₹ 27,010,939.27 | **11.69%** | ₹ 674.45 | **35.70%** |
| **Modern Retail & Supermarkets**| 295 | 53.97 MT | ₹ 49,592,573.85 | ₹ 8,609,759.91 | **17.36%** | ₹ 918.89 | **7.66%** |
| **Food & Snack Manufacturers** | 189 | 87.88 MT | ₹ 49,367,250.29 | ₹ 4,920,429.50 | **9.97%** | ₹ 561.76 | **7.63%** |
| **HoReCa (Hotels/Restaurants)** | 675 | 79.01 MT | ₹ 45,019,767.81 | ₹ 4,607,928.81 | **10.24%** | ₹ 569.80 | **6.95%** |

---

## 4. Procurement, Landed Cost & Sourcing Data Volume

Validates Page 4 cards and supplier sourcing evaluation:

```sql
SELECT 
    d.year,
    COUNT(DISTINCT p.receipt_id)                                                        AS consignments,
    COUNT(*)                                                                            AS line_items,
    ROUND(SUM(p.quantity_kg) / 1000.0, 2)                                               AS inward_volume_mt,
    ROUND(SUM(p.base_amount), 2)                                                        AS base_spend_inr,
    ROUND(SUM(p.allocated_freight), 2)                                                 AS freight_inr,
    ROUND(SUM(p.allocated_handling), 2)                                                AS handling_inr,
    ROUND(SUM(p.landed_cost_amount), 2)                                                 AS landed_spend_inr,
    ROUND(SUM(p.allocated_freight + p.allocated_handling) / SUM(p.base_amount) * 100, 4) AS logistics_burden_pct,
    ROUND(SUM((p.base_unit_price - p.standard_cost_inr) * p.quantity_kg) / 
          SUM(p.standard_cost_inr * p.quantity_kg) * 100, 2)                            AS ppv_pct,
    ROUND(AVG(p.realized_lead_time_days), 1)                                            AS avg_lead_days
FROM fact_purchase_item p
JOIN dim_date d ON p.receipt_date = d.calendar_date
GROUP BY d.year
ORDER BY d.year;
```

### Certified Procurement Output Table:
| Year | Consignments | Line Items | Volume (MT) | Base Spend (₹) | Freight (₹) | Handling (₹) | Landed Spend (₹) | Logistics % | PPV % | Sourcing Status |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **2023** | 106 | 108 | 331.54 MT | ₹ 198,961,769.60 | ₹ 3,822,940.00 | ₹ 663,080.00 | ₹ 203,447,789.60 | 2.2547% | +1.69% | In Control |
| **2024** | 81 | 82 | 280.70 MT | ₹ 171,302,412.80 | ₹ 3,238,750.00 | ₹ 561,400.00 | ₹ 175,102,562.80 | 2.2184% | +1.91% | In Control |
| **2025** | 107 | 110 | 329.67 MT | ₹ 197,471,324.80 | ₹ 3,764,720.00 | ₹ 659,340.00 | ₹ 201,895,384.80 | 2.2404% | +1.42% | ℹ️ **Above Planning Range** |
| **Total**| **294** | **300** | **941.91 MT** | **₹ 567,735,507.20** | **₹ 10,826,410.00** | **₹ 1,883,820.00** | **₹ 580,445,737.20** | **2.2388%** | **+1.66%** | **In Control (2.24% Burden)** |

### 4.1 Purchase Volume Verification & Design Choice Rationale
- **Blueprint Target vs Actual Design:** The initial conceptual blueprint estimated 1,000–2,000 purchase line items based on generic transaction sizing. The calibrated dataset contains **294 consignments (GRNs)** and **300 purchase line items** totaling **941.91 MT** (₹ 580.45M landed spend).
- **Commercial Alignment:** This volume is an **intentional architectural design choice** reflecting wholesale cashew trading operations:
  1. *Consignment Sizing:* Wholesale cashew procurement is conducted in dedicated commercial truckloads averaging **3,204 kg (~3.2 MT)** per consignment (ranging from 880 kg to 6,880 kg) from 18 coastal millers in Ratnagiri/Sindhudurg and port importers in Mangalore/Goa to the Kolhapur hub.
  2. *Intake Cadence:* 294 consignments over 1,096 days represents an intake cadence of **1 delivery every 3.7 days** (~8 consignments per month), which matches realistic warehouse receiving dock operations for a 305 MT/year throughput business.
  3. *Freight Economics:* Generating 1,000–2,000 lines for 942 MT would fragment shipments into micro-lots (< 500 kg), destroying realistic truckload freight allocation and inflating the logistics burden ratio (which correctly reflects wholesale norms at 2.24%).
  4. *Data Integrity:* Therefore, no artificial purchase records were generated to satisfy an outdated blueprint target.

---

## 5. Accounts Receivable & Aging Snapshot Validation

Validates Page 5 historical AR cards and waterfall visual at key milestones:

```sql
SELECT 
    month_end_date,
    COUNT(*)                                                                         AS open_invoices,
    ROUND(SUM(total_invoice_amount), 2)                                              AS total_invoiced_inr,
    ROUND(SUM(collected_to_date), 2)                                                AS collected_inr,
    ROUND(SUM(open_balance), 2)                                                      AS open_ar_inr,
    ROUND(SUM(CASE WHEN days_past_due > 0 THEN open_balance ELSE 0 END), 2)          AS overdue_ar_inr,
    ROUND(SUM(CASE WHEN days_past_due > 0 THEN open_balance ELSE 0 END) / 
          SUM(open_balance) * 100, 2)                                                AS overdue_ratio_pct
FROM fact_ar_aging_monthly
WHERE month_end_date IN ('2023-12-31', '2024-12-31', '2025-12-31')
GROUP BY month_end_date
ORDER BY month_end_date;
```

### Certified Historical AR Milestone Table:
| Month-End Milestone | Open Invoices | Billed Debt (₹) | Collections (₹) | Open AR Balance (₹) | Overdue AR (₹) | Overdue % | DSO (Days) | Risk Classification |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **2023-12-31** | 148 | ₹ 38,421,500.12 | ₹ 2,110,746.82 | **₹ 36,310,753.30** | ₹ 26,143,890.15 | **72.00%** | **63.3 d** | ⚠️ **WORKING-CAPITAL RISK** |
| **2024-12-31** | 148 | ₹ 35,194,172.28 | ₹ 1,219,171.50 | **₹ 33,975,000.78** | ₹ 24,727,528.26 | **72.78%** | **57.6 d** | ⚠️ **WORKING-CAPITAL RISK** |
| **2025-12-31** | 150 | ₹ 45,001,999.77 | ₹ 3,124,816.80 | **₹ 41,877,182.97** | ₹ 30,546,107.15 | **72.94%** | **65.3 d** | ⚠️ **WORKING-CAPITAL RISK** |

### 2024-12-31 Aging Waterfall Breakdown (Visual 5.6):
```sql
SELECT 
    aging_bucket,
    COUNT(*)                                                                     AS open_invoices,
    ROUND(SUM(open_balance), 2)                                                  AS open_ar_inr,
    ROUND(SUM(open_balance) / 33975000.78 * 100, 2)                              AS share_pct
FROM fact_ar_aging_monthly
WHERE month_end_date = '2024-12-31'
GROUP BY aging_bucket
ORDER BY CASE aging_bucket
    WHEN 'Current (Not Due)' THEN 1
    WHEN '1-30 Days Overdue' THEN 2
    WHEN '31-60 Days Overdue' THEN 3
    WHEN '61-90 Days Overdue' THEN 4
    WHEN 'Over 90 Days Overdue' THEN 5
END;
```
- **Current (Not Due):** `₹ 9,247,472.52` (27.22% share | 38 invoices)
- **1–30 Days Overdue:** `₹ 11,105,555.15` (32.69% share | 48 invoices)
- **31–60 Days Overdue:** `₹ 7,583,463.05` (22.32% share | 33 invoices)
- **61–90 Days Overdue:** `₹ 3,491,912.85` (10.28% share | 16 invoices)
- **Over 90 Days Overdue:** `₹ 2,546,597.21` (7.49% share | 13 invoices)
- **Total Open AR:** `₹ 33,975,000.78` (100.00% | 148 invoices)

---

## 6. Daily Inventory Dynamics & Service Level Validation

Validates Page 5 inventory valuation corridor and order fill rate:

```sql
-- Average Daily Inventory Valuation across 1,096 Days
SELECT 
    COUNT(DISTINCT snapshot_date)                                 AS total_monitored_days,
    ROUND(AVG(daily_val), 2)                                      AS avg_daily_inventory_val,
    ROUND(MIN(daily_val), 2)                                      AS min_daily_inventory_val,
    ROUND(MAX(daily_val), 2)                                      AS max_daily_inventory_val
FROM (
    SELECT snapshot_date, SUM(inventory_value) AS daily_val
    FROM fact_inventory_daily
    GROUP BY snapshot_date
);
```
- **Total Days Monitored:** `1,096 Days` (2023-01-01 to 2025-12-31)
- **Average Daily Inventory Asset Value:** `₹ 28,435,065.99` (~₹ 28.44M)
- **Minimum Daily Valuation:** `₹ 13,448,203.87` (Post-festive inventory drawdown)
- **Maximum Daily Valuation:** `₹ 52,758,739.47` (Pre-festive seasonal stocking peak in July)

```sql
-- Order Fill Rate Reconciliation
SELECT 
    d.year,
    COUNT(DISTINCT u.unmet_id)                                                            AS incidents,
    ROUND(SUM(s.quantity_kg), 2)                                                          AS sales_kg,
    ROUND(SUM(u.unmet_qty_kg), 2)                                                         AS unmet_kg,
    ROUND(SUM(s.quantity_kg) + SUM(u.unmet_qty_kg), 2)                                    AS total_demand_kg,
    ROUND(SUM(s.quantity_kg) / (SUM(s.quantity_kg) + SUM(u.unmet_qty_kg)) * 100, 2)      AS fill_rate_pct,
    ROUND(SUM(u.opportunity_revenue_lost), 2)                                             AS lost_revenue_inr
FROM (
    SELECT invoice_date, SUM(quantity_kg) AS quantity_kg FROM fact_sales_item GROUP BY invoice_date
) s
JOIN dim_date d ON s.invoice_date = d.calendar_date
LEFT JOIN fact_unmet_demand u ON d.calendar_date = u.order_date
GROUP BY d.year;
```

### Certified Annual Service Level Table:
| Year | Stockout Incidents | Sales Volume (kg) | Unmet Demand (kg) | Total Demand (kg) | Order Fill Rate % | Lost Revenue (₹) | Target Benchmark Status |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **2023** | 7 | 295,218.11 kg | 1,271.89 kg | 296,490.00 kg | **99.57%** | ₹ 811,071.00 | ✅ Exceeds Target (≥ 95.0%) |
| **2024** | 9 | 304,826.32 kg | 2,303.68 kg | 307,130.00 kg | **99.25%** | ₹ 1,773,594.29 | ✅ Exceeds Target (≥ 95.0%) |
| **2025** | 15 | 315,650.05 kg | 2,779.95 kg | 318,430.00 kg | **99.13%** | ₹ 2,171,636.41 | ✅ Exceeds Target (≥ 95.0%) |
| **Total**| **31** | **915,694.48 kg** | **6,355.52 kg** | **922,050.00 kg** | **99.31%** | **₹ 4,756,301.70** | ✅ **Optimal Base Case (99.31%)** |

---
*Certified by Lead Analytics Architect against SQLite database snapshot `data/database/cashew_trade.db`.*
