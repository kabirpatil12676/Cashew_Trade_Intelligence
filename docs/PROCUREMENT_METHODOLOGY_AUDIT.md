# Procurement & Supplier Intelligence Methodology Audit
## Cashew Trade Intelligence — Konkan Kernel Traders

**Document ID:** `docs/PROCUREMENT_METHODOLOGY_AUDIT.md`  
**Author:** Senior Analytics Architect & Financial Data Auditor  
**Entity:** Konkan Kernel Traders (Kolhapur, Maharashtra)  
**Date:** November 11, 2026  
**Status:** **AUDITED & CERTIFIED FOR POWER BI IMPLEMENTATION**  
**Target Power BI Page:** Page 4 — Procurement & Supplier Intelligence  

---

> [!IMPORTANT]
> ### ⚠️ SYNTHETIC DATA DISCLOSURE & AUDIT RIGOR
> All procurement consignments, Goods Receipt Notes (GRNs), supplier profiles, base amounts, freight allocations, landed costs, and tax schedules referenced herein are **100% synthetically generated** using a deterministic pseudorandom simulation engine anchored to **`SEED = 42`**. No real-world commercial records or proprietary pricing were utilized. Every metric in this report has been verified against the production SQLite database (`data/database/cashew_trade.db`) and cross-checked for absolute mathematical consistency.

---

## 1. Executive Summary & Audit Context

As part of the production implementation of the **Cashew Trade Intelligence** Power BI solution, this audit establishes the certified accounting logic, star-schema relationship behavior, and DAX semantic formulas for **Dashboard Page 4: Procurement & Supplier Intelligence**.

### Key Sourcing Scale & Baseline Metrics (2023–2025 Certified Ground Truth)
- **Total Inward Procurement Volume:** **941.91 MT** (941,910.00 kg) across 3 years.
  - *2023:* 331.54 MT | *2024:* 280.70 MT | *2025:* 329.67 MT (Above Planning Range)
- **Total Landed Procurement Spend:** **₹ 580,445,737.20** (₹ 580.45M).
  - *2023:* ₹ 203.45M | *2024:* ₹ 175.10M | *2025:* ₹ 201.90M (Above Planning Range)
- **Total Base Kernel Sourcing Spend:** **₹ 567,735,507.20** (ex-freight, ex-handling, ex-GST).
- **Inbound Logistics Friction Spend:** **₹ 12,710,230.00** (Freight: ₹ 10.83M, Handling: ₹ 1.88M).
- **Logistics Burden Ratio:** **2.24%** (Strictly within the 1.80%–2.50% commercial benchmark).
- **Average Landed Sourcing Cost:** **₹ 616.24 / kg** (2023: ₹ 613.64, 2024: ₹ 623.81, 2025: ₹ 612.42).
- **Purchase Price Variance (PPV):** **+1.66%** (+₹ 9.84 / kg; Unfavourable premium over standard cost, but well inside the $\pm 2.50\%$ governance tolerance).
- **Supplier Base:** **18 Active Qualified Vendors** across Maharashtra (9), Karnataka (6), and Goa (3).
- **Consignment Cadence:** **294 Goods Receipt Notes (GRNs)** and **300 purchase line items** (1 receipt every 3.7 days; ~3.2 MT per truckload delivery).

---

## 2. Schema Architecture & Table Grain Audit

A rigorous inspection of table grains and physical columns was conducted via SQLite PRAGMA and SQL cross-joins.

```
       [dim_supplier] (18 Rows)
       PK: supplier_id
              |
              | 1 : * (R08 - Active)
              v
[dim_date] --------(R05 - Active: receipt_date)-------> [fact_purchase_item] (300 Rows)
PK: calendar_date --(R06 - Inactive: order_date)------> PK: receipt_item_id
              ^                                         FK: receipt_id (Header)
              | 1 : * (R07 - Active)                    FK: sku_id
       [dim_product] (14 Rows)                          FK: supplier_id
       PK: sku_id
```

### Table Grains & Key Foreign Keys
1. **`purchase_receipts` (Header Grain — 294 Rows):**
   - **Primary Key:** `receipt_id` (`GRN-000001` to `GRN-000294`).
   - Represents physical commercial truckloads arriving at the Kolhapur central warehouse.
   - Contains header-level totals: `total_quantity_kg`, `subtotal_amount`, `freight_charges`, `handling_charges`, `gst_amount`, `total_receipt_amount`, `payment_status`.
2. **`purchase_receipt_items` (Line-Item Grain — 300 Rows):**
   - **Primary Key:** `receipt_item_id` (`RITM-000001` to `RITM-000300`).
   - **Foreign Keys:** `receipt_id`, `sku_id`.
   - Represents SKU-level dispatches within each consignment.
   - **Distribution of Lines per Receipt:**
     - 288 receipts contain exactly **1 line item** (single-SKU bulk truckloads).
     - 6 receipts contain exactly **2 line items** (multi-SKU mixed consignments).
     - Total items: $288 \times 1 + 6 \times 2 = 300\text{ rows}$.
3. **`fact_purchase_item` (Analytical Fact View — 300 Rows):**
   - Denormalized analytical star-schema fact table feeding Power BI.
   - Evaluated at the **`receipt_item_id` grain**.
4. **`dim_supplier` (Master Dimension View — 18 Rows):**
   - **Primary Key:** `supplier_id` (`SUPP-001` to `SUPP-018`).
   - Contains master vendor attributes: `supplier_name`, `supplier_type`, `city`, `state`, `state_code`, `lead_time_days`, `payment_terms_days`, `quality_rating`, `is_active`, `quality_band`, `logistics_tier`.

---

## 3. Financial Logic, Grain Traps & GST Reconciliation

### 3.1 Line-Item Additive Fields vs. Repeated Header Traps

Because 6 receipts contain 2 line items, joining `purchase_receipts` to `purchase_receipt_items` creates a classic **fan-out / header-duplication risk**.

| Column in `fact_purchase_item` | Financial Nature | Table of Origin | Grain / Additive Property | Naive SUM over 300 rows | Certified Ground Truth | Fatal Overstatement Risk |
|---|---|---|---|:---:|:---:|:---:|
| `base_amount` | Kernel Net Cost | `purchase_receipt_items` | **Line Item (Additive)** | ₹ 567,735,507.20 | ₹ 567,735,507.20 | **₹ 0.00 (Safe)** |
| `allocated_freight` | Inward Transport | `purchase_receipt_items` | **Line Item (Additive)** | ₹ 10,826,410.00 | ₹ 10,826,410.00 | **₹ 0.00 (Safe)** |
| `allocated_handling` | Dock Unloading | `purchase_receipt_items` | **Line Item (Additive)** | ₹ 1,883,820.00 | ₹ 1,883,820.00 | **₹ 0.00 (Safe)** |
| `landed_cost_amount` | Capitalized Inventory | `purchase_receipt_items` | **Line Item (Additive)** | ₹ 580,445,737.20 | ₹ 580,445,737.20 | **₹ 0.00 (Safe)** |
| `gst_amount` | Input Tax Credit | `purchase_receipt_items` | **Line Item (Additive)** | ₹ 28,841,905.64 | ₹ 28,841,905.64 | **₹ 0.00 (Safe)** |
| `quantity_kg` | Net Weight (kg) | `purchase_receipt_items` | **Line Item (Additive)** | 941,910.00 kg | 941,910.00 kg | **0.00 kg (Safe)** |
| `receipt_freight_total` | Inward Transport | `purchase_receipts` | **Header (Repeated)** | **₹ 11,208,880.00** | **₹ 10,826,410.00** | ⚠️ **+₹ 382,470.00 (+3.53%)** |
| `receipt_handling_total`| Dock Unloading | `purchase_receipts` | **Header (Repeated)** | **₹ 1,950,220.00** | **₹ 1,883,820.00** | ⚠️ **+₹ 66,400.00 (+3.53%)** |
| `receipt_total_qty_kg` | Net Weight (kg) | `purchase_receipts` | **Header (Repeated)** | **975,110.00 kg** | **941,910.00 kg** | ⚠️ **+33,200.00 kg (+3.52%)** |
| `total_receipt_amount` | Total Invoice Cash | `purchase_receipts` | **Header (Repeated)** | **₹ 630,975,721.83** | **₹ 609,287,642.84** | ⚠️ **+₹ 21,688,078.99 (+3.56%)** |

> [!CAUTION]
> ### 🚨 CRITICAL GRAIN ENFORCEMENT RULE
> In DAX measures, **NEVER** write `SUM(fact_purchase_item[total_receipt_amount])` or `SUM(fact_purchase_item[receipt_freight_total])`. Doing so aggregates header values across line items and inflates procurement financials by ~₹ 21.69M!
> **Mandatory Rule:** All financial and physical measures must aggregate exclusively from line-item allocated fields: `base_amount`, `allocated_freight`, `allocated_handling`, `landed_cost_amount`, `quantity_kg`, and line `gst_amount`.

### 3.2 Distinguishing Procurement Cost vs. Cash Outflow & GST Accounting

Under Indian Goods & Services Tax (GST) statutes and Indian Accounting Standards (Ind AS 2 / AS 2):
1. **Kernel Procurement Base Value (₹ 567.74M):** Raw kernel invoice value excluding logistics and statutory tax.
2. **Logistics Friction Expenditure (₹ 12.71M):** Direct freight (₹ 10.83M) and handling (₹ 1.88M) necessary to bring inventory to its present location and condition.
3. **Landed Procurement Cost (₹ 580.45M):**
   $$\text{Landed Cost} = \text{Base Amount} + \text{Allocated Freight} + \text{Allocated Handling}$$
   This amount is **capitalized directly into inventory asset value** on the balance sheet and forms Cost of Goods Sold (COGS) upon dispatch.
4. **Input Tax Credit (ITC - ₹ 28.84M):** Statutory 5% GST paid to suppliers is **NOT an expense and NOT capitalized into inventory**. It is recorded as a current asset (GST Input Credit) and offset against output GST collected on customer sales invoices:
   $$\text{Net GST Remitted to Government} = \text{Output GST Collected (₹ 32.96M)} - \text{Input GST Credit (₹ 28.84M)} = \mathbf{₹ 4,120,646.69}$$
5. **Gross Cash Outflow to Suppliers (₹ 609.29M):**
   $$\text{Total Invoice Cash Outflow} = \text{Landed Cost} + \text{Input GST} = ₹ 580,445,737.20 + ₹ 28,841,905.64 = \mathbf{₹ 609,287,642.84}$$
   *Settlement Verification:* In `purchase_receipts`, `payment_status = 'Paid'` for all 294 receipts. Konkan Kernel Traders maintains 100% remittance compliance within agreed credit terms (10–30 days).

---

## 4. Procurement KPI Audit — The 10 Essential Metrics

---

### KPI 1: Total Procurement Spend (Total Landed Procurement Spend)

- **Business Definition:** Total capitalized cash committed to acquiring cashew kernel inventory, including raw kernel cost, inward transport freight, and warehouse handling.
- **DAX Formula:**
  ```dax
  Total Landed Procurement Spend = 
  SUM(fact_purchase_item[landed_cost_amount])
  ```
- **Source Table & Column:** `fact_purchase_item[landed_cost_amount]`
- **Formatting:** Currency (`₹#,##0.00`)
- **SQL Ground-Truth Validation Query:**
  ```sql
  SELECT ROUND(SUM(landed_cost_amount), 2) FROM fact_purchase_item;
  ```
- **Certified Ground-Truth Values:**
  - *Unfiltered (3-Year Total):* **₹ 580,445,737.20**
  - *2023:* **₹ 203,447,789.60**
  - *2024:* **₹ 175,102,562.80**
  - *2025:* **₹ 201,895,384.80** (ℹ️ Above Planning Range ₹ 155M–₹ 185M)

---

### KPI 2: Total Purchase Volume (MT)

- **Business Definition:** Total physical net weight of raw cashew kernel consignments delivered to the central warehouse, expressed in Metric Tons (MT).
- **DAX Formula:**
  ```dax
  Total Inward Purchased (MT) = 
  DIVIDE(SUM(fact_purchase_item[quantity_kg]), 1000, 0)
  ```
- **Source Table & Column:** `fact_purchase_item[quantity_kg]`
- **Formatting:** Decimal (`#,##0.00 MT`)
- **SQL Ground-Truth Validation Query:**
  ```sql
  SELECT ROUND(SUM(quantity_kg) / 1000.0, 2) FROM fact_purchase_item;
  ```
- **Certified Ground-Truth Values:**
  - *Unfiltered (3-Year Total):* **941.91 MT** (941,910.00 kg)
  - *2023:* **331.54 MT** (331,540.00 kg)
  - *2024:* **280.70 MT** (280,700.00 kg)
  - *2025:* **329.67 MT** (329,670.00 kg)

---

### KPI 3: Active Suppliers

- **Business Definition:** Total count of qualified, approved vendor profiles registered in master data eligible to supply cashew consignments.
- **DAX Formula:**
  ```dax
  Active Suppliers = 
  CALCULATE(
      COUNTROWS(dim_supplier),
      dim_supplier[is_active] = TRUE()
  )
  ```
- **Source Table & Column:** `dim_supplier[is_active]`
- **Formatting:** Whole Number (`#,##0`)
- **SQL Ground-Truth Validation Query:**
  ```sql
  SELECT COUNT(*) FROM suppliers WHERE is_active = 1;
  ```
- **Certified Ground-Truth Values:**
  - *Unfiltered (Total Registered Active):* **18**
  - *2023:* **18**
  - *2024:* **18**
  - *2025:* **18**

---

### KPI 4: Suppliers with Purchase Transactions

- **Business Definition:** Distinct count of suppliers who actually fulfilled at least one inward consignment during the active reporting period.
- **DAX Formula:**
  ```dax
  Suppliers with Purchase Transactions = 
  DISTINCTCOUNT(fact_purchase_item[supplier_id])
  ```
- **Source Table & Column:** `fact_purchase_item[supplier_id]`
- **Formatting:** Whole Number (`#,##0`)
- **SQL Ground-Truth Validation Query:**
  ```sql
  SELECT COUNT(DISTINCT supplier_id) FROM fact_purchase_item;
  ```
- **Certified Ground-Truth Values:**
  - *Unfiltered (3-Year Active):* **18**
  - *2023:* **18**
  - *2024:* **18**
  - *2025:* **18**
  *(Significance: 100% active supplier engagement rate across every single operating year).*

---

### KPI 5: Average Landed Cost per kg

- **Business Definition:** Volume-weighted average capitalized acquisition cost per kilogram of cashew kernels delivered into the warehouse.
- **DAX Formula:**
  ```dax
  Average Landed Sourcing Cost = 
  DIVIDE([Total Landed Procurement Spend], SUM(fact_purchase_item[quantity_kg]), 0)
  ```
- **Source Table & Column:** `fact_purchase_item[landed_cost_amount]`, `fact_purchase_item[quantity_kg]`
- **Formatting:** Currency (`₹#,##0.00 / kg`)
- **SQL Ground-Truth Validation Query:**
  ```sql
  SELECT ROUND(SUM(landed_cost_amount) / SUM(quantity_kg), 2) FROM fact_purchase_item;
  ```
- **Certified Ground-Truth Values:**
  - *Unfiltered (3-Year Total):* **₹ 616.24 / kg** (exact: 616.2433)
  - *2023:* **₹ 613.64 / kg** (exact: 613.6448)
  - *2024:* **₹ 623.81 / kg** (exact: 623.8068)
  - *2025:* **₹ 612.42 / kg** (exact: 612.4166)

---

### KPI 6: Average Supplier Lead Time

- **Business Definition:** Average elapsed duration in days from Purchase Order commitment to physical dock delivery at the Kolhapur warehouse.
- **Methodological Distinction (Line-level vs Receipt-level):**
  - *Line-Level Average (Current DAX Measure):* Averages across all 300 fact table rows.
  - *Receipt-Level Average (Consignment Grain):* Averages across the 294 distinct GRNs, preventing 6 multi-line consignments from being double-weighted.
- **Recommended DAX Formula (Receipt Grain):**
  ```dax
  Average Realized Lead Time Days = 
  AVERAGEX(
      VALUES(fact_purchase_item[receipt_id]),
      CALCULATE(MAX(fact_purchase_item[realized_lead_time_days]))
  )
  ```
  *(Alternative simple line formula: `AVERAGEX(fact_purchase_item, fact_purchase_item[realized_lead_time_days])`)*
- **Source Table & Column:** `fact_purchase_item[realized_lead_time_days]`, `fact_purchase_item[receipt_id]`
- **Formatting:** Decimal (`0.0 Days`)
- **SQL Ground-Truth Validation Query:**
  ```sql
  -- Receipt Level:
  SELECT ROUND(AVG(rcpt_lead), 1) FROM (
      SELECT receipt_id, MAX(realized_lead_time_days) AS rcpt_lead 
      FROM fact_purchase_item GROUP BY receipt_id
  );
  -- Line Level:
  SELECT ROUND(AVG(realized_lead_time_days), 1) FROM fact_purchase_item;
  ```
- **Certified Ground-Truth Values:**
  - *Unfiltered:* **5.4 Days** (Receipt: 5.39d | Line: 5.39d)
  - *2023:* **5.4 Days** (Receipt: 5.40d | Line: 5.35d)
  - *2024:* **5.2 Days** (Receipt: 5.19d | Line: 5.20d)
  - *2025:* **5.5 Days** (Receipt: 5.54d | Line: 5.58d)
  *(Benchmark: Nominal contractual lead time in master data averages 4.94 days).*

---

### KPI 7: Purchase Price Variance per kg

- **Business Definition:** Volume-weighted monetary variance per kilogram between actual raw purchase price and the standard baseline cost.
- **Sign Convention:** Positive ($+$) indicates actual price paid exceeded standard cost (**Unfavourable** cost premium). Negative ($-$) indicates actual price paid was below standard (**Favourable** cost savings).
- **DAX Formula:**
  ```dax
  Purchase Price Variance per kg = 
  VAR ActualBase = SUM(fact_purchase_item[base_amount])
  VAR StandardBase = SUMX(fact_purchase_item, fact_purchase_item[quantity_kg] * RELATED(dim_product[standard_cost_inr]))
  VAR TotalVolume = SUM(fact_purchase_item[quantity_kg])
  RETURN
  DIVIDE(ActualBase - StandardBase, TotalVolume, 0)
  ```
- **Source Table & Column:** `fact_purchase_item[base_amount]`, `fact_purchase_item[quantity_kg]`, `dim_product[standard_cost_inr]`
- **Formatting:** Currency (`₹#,##0.00 / kg`)
- **SQL Ground-Truth Validation Query:**
  ```sql
  SELECT ROUND(SUM((base_unit_price - standard_cost_inr) * quantity_kg) / SUM(quantity_kg), 2)
  FROM fact_purchase_item;
  ```
- **Certified Ground-Truth Values:**
  - *Unfiltered (3-Year Total):* **+₹ 9.84 / kg** (exact: 9.8420)
  - *2023:* **+₹ 9.99 / kg** (exact: 9.9866)
  - *2024:* **+₹ 11.41 / kg** (exact: 11.4144)
  - *2025:* **+₹ 8.36 / kg** (exact: 8.3578)

---

### KPI 8: Purchase Price Variance %

- **Business Definition:** Percentage premium or discount conceded against standard benchmark cost on a quantity-weighted basis. Target tolerance: $\pm 2.50\%$.
- **DAX Formula:**
  ```dax
  Purchase Price Variance % = 
  VAR ActualBase = SUM(fact_purchase_item[base_amount])
  VAR StandardBase = SUMX(fact_purchase_item, fact_purchase_item[quantity_kg] * RELATED(dim_product[standard_cost_inr]))
  RETURN
  DIVIDE(ActualBase - StandardBase, StandardBase, 0)
  ```
- **Source Table & Column:** `fact_purchase_item[base_amount]`, `dim_product[standard_cost_inr]`
- **Formatting:** Percentage (`0.00%` with dynamic format string `+0.00%;-0.00%;0.00%`)
- **SQL Ground-Truth Validation Query:**
  ```sql
  SELECT ROUND(SUM((base_unit_price - standard_cost_inr) * quantity_kg) / 
               SUM(standard_cost_inr * quantity_kg) * 100, 2)
  FROM fact_purchase_item;
  ```
- **Certified Ground-Truth Values:**
  - *Unfiltered (3-Year Total):* **+1.66%** (In Target Band $\pm 2.50\%$)
  - *2023:* **+1.69%**
  - *2024:* **+1.91%**
  - *2025:* **+1.42%**

---

### KPI 9: Freight and Handling Cost (Total Logistics Friction Spend)

- **Business Definition:** Total inbound logistics transportation freight and dock handling labor incurred to receive cashew consignments.
- **DAX Formula:**
  ```dax
  Total Logistics Friction Spend = 
  SUM(fact_purchase_item[allocated_freight]) + SUM(fact_purchase_item[allocated_handling])
  ```
- **Source Table & Column:** `fact_purchase_item[allocated_freight]`, `fact_purchase_item[allocated_handling]`
- **Formatting:** Currency (`₹#,##0.00`)
- **SQL Ground-Truth Validation Query:**
  ```sql
  SELECT ROUND(SUM(allocated_freight + allocated_handling), 2) FROM fact_purchase_item;
  ```
- **Certified Ground-Truth Values:**
  - *Unfiltered (3-Year Total):* **₹ 12,710,230.00** (Freight: ₹ 10.83M, Handling: ₹ 1.88M)
  - *2023:* **₹ 4,486,020.00** (Freight: ₹ 3.82M, Handling: ₹ 0.66M)
  - *2024:* **₹ 3,800,150.00** (Freight: ₹ 3.24M, Handling: ₹ 0.56M)
  - *2025:* **₹ 4,424,060.00** (Freight: ₹ 3.76M, Handling: ₹ 0.66M)
  *(Logistics Burden % relative to Base Spend: **2.24%**, within target band 1.80%–2.50%).*

---

### KPI 10: Average Supplier Quality Rating

- **Business Definition:** Volume-weighted average quality score (scale 1.0 to 5.0) of inward cashew deliveries based on kernel moisture, grading accuracy, and kernel defect rate.
- **DAX Formula (Volume-Weighted):**
  ```dax
  Average Supplier Quality Rating = 
  DIVIDE(
      SUMX(fact_purchase_item, fact_purchase_item[quality_rating] * fact_purchase_item[quantity_kg]),
      SUM(fact_purchase_item[quantity_kg]),
      0
  )
  ```
- **Source Table & Column:** `fact_purchase_item[quality_rating]`, `fact_purchase_item[quantity_kg]`
- **Formatting:** Decimal (`0.00 / 5.0`)
- **SQL Ground-Truth Validation Query:**
  ```sql
  SELECT ROUND(SUM(quality_rating * quantity_kg) / SUM(quantity_kg), 2) FROM fact_purchase_item;
  ```
- **Certified Ground-Truth Values:**
  - *Unfiltered (3-Year Total):* **4.50 / 5.0** (exact: 4.5007)
  - *2023:* **4.49 / 5.0** (exact: 4.4894)
  - *2024:* **4.51 / 5.0** (exact: 4.5080)
  - *2025:* **4.51 / 5.0** (exact: 4.5058)
  *(Master Vendor Unweighted Average: 4.50 / 5.0).*

---

## 5. Supplier Performance & Sourcing Risk Analysis

### 5.1 Vendor Performance Matrix (All 18 Sourcing Partners)

The table below compiles 3-year performance across spend, volume, landed cost, lead times, PPV premium, and quality band:

| Supplier ID | Supplier Name | Partner Classification | State | Total Spend (₹) | Spend Share % | Total Volume (MT) | Avg Landed Cost/kg | Avg Lead Time | PPV % | Quality Band |
|:---:|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **SUPP-001** | Sawantwadi Cashew Processors Pvt Ltd | Primary RCN Processor & Miller | MH | ₹ 54,085,919.30 | **9.32%** | 92.62 MT | ₹ 583.96 | 4.0d | +1.19% | Preferred (4.75) |
| **SUPP-009** | Dakshina Cashew Mills | Port Importer & Processor | KA | ₹ 48,846,810.90 | **8.42%** | 76.40 MT | ₹ 639.36 | 7.2d | +0.99% | Preferred (4.50) |
| **SUPP-016** | Sangli Dry Fruit Merchants Syndicate | Wholesale Aggregator & Broker | MH | ₹ 48,797,773.60 | **8.41%** | 78.53 MT | ₹ 621.39 | 3.6d | +2.52% | Approved (4.25) |
| **SUPP-004** | Ratnagiri Premium Kernels LLP | Primary RCN Processor & Miller | MH | ₹ 43,763,263.30 | **7.54%** | 70.17 MT | ₹ 623.67 | 4.3d | +1.68% | Preferred (4.65) |
| **SUPP-003** | Sindhudurg Cashew Millers Cooperative | Primary RCN Processor & Miller | MH | ₹ 36,560,698.00 | **6.30%** | 57.33 MT | ₹ 637.72 | 6.8d | +1.95% | Approved (4.40) |
| **SUPP-012** | Ponda Cashew Industries Pvt Ltd | Regional Processing Mill | GA | ₹ 35,899,526.60 | **6.18%** | 55.66 MT | ₹ 644.98 | 4.7d | +2.57% | Preferred (4.55) |
| **SUPP-014** | Belgaum Cashew Roasting & Mills | Regional Processing Mill | KA | ₹ 35,875,169.90 | **6.18%** | 61.75 MT | ₹ 580.97 | 3.5d | +1.25% | Approved (4.40) |
| **SUPP-010** | Udupi Marine & Agro Imports | Port Importer & Processor | KA | ₹ 32,446,326.30 | **5.59%** | 53.79 MT | ₹ 603.20 | 8.8d | +1.09% | Approved (4.45) |
| **SUPP-018** | Bunder Cashew Trading Agency | Wholesale Aggregator & Broker | KA | ₹ 29,088,417.00 | **5.01%** | 45.81 MT | ₹ 634.98 | 6.2d | +1.97% | Approved (4.15) |
| **SUPP-013** | Mandovi Agro Products | Regional Processing Mill | GA | ₹ 28,158,447.60 | **4.85%** | 44.76 MT | ₹ 629.10 | 5.6d | +1.53% | Approved (4.30) |
| **SUPP-002** | Konkan Agro Processing Works | Primary RCN Processor & Miller | MH | ₹ 27,131,817.50 | **4.67%** | 42.73 MT | ₹ 634.96 | 5.7d | +1.32% | Preferred (4.80) |
| **SUPP-015** | Kolhapur Agro Commodity Processors | Regional Processing Mill | MH | ₹ 27,028,091.40 | **4.66%** | 45.10 MT | ₹ 599.29 | 2.9d | +2.33% | Preferred (4.65) |
| **SUPP-006** | Western Ghats Cashew Products | Primary RCN Processor & Miller | MH | ₹ 26,004,427.20 | **4.48%** | 43.84 MT | ₹ 593.17 | 6.2d | +1.61% | Approved (4.35) |
| **SUPP-005** | Malvan Coastal Cashew Industries | Primary RCN Processor & Miller | MH | ₹ 25,424,337.80 | **4.38%** | 41.80 MT | ₹ 608.24 | 5.5d | +2.21% | Preferred (4.55) |
| **SUPP-007** | Mangalore Port Importers & Processors | Port Importer & Processor | KA | ₹ 22,468,435.00 | **3.87%** | 36.85 MT | ₹ 609.73 | 7.3d | +1.59% | Preferred (4.70) |
| **SUPP-011** | Goa Cashew Processing Unit | Regional Processing Mill | GA | ₹ 20,470,691.40 | **3.53%** | 33.83 MT | ₹ 605.10 | 4.5d | +1.23% | Preferred (4.60) |
| **SUPP-008** | Canara Cashew Import Corporation | Port Importer & Processor | KA | ₹ 20,382,875.40 | **3.51%** | 32.40 MT | ₹ 629.10 | 8.6d | +1.22% | Preferred (4.60) |
| **SUPP-017** | Kolhapur Grain & Nut Brokers | Wholesale Aggregator & Broker | MH | ₹ 18,012,709.00 | **3.10%** | 28.54 MT | ₹ 631.14 | 3.0d | +1.54% | Approved (4.30) |

### 5.2 Sourcing Concentration & Dependency Risk

- **Top 1 Vendor Share (Sawantwadi Cashew):** **9.32%** of total spend (No single supplier dominates > 10%).
- **Top 3 Vendor Share:** **26.15%** (₹ 151.73M spend).
- **Top 5 Vendor Share:** **39.99%** (₹ 232.06M spend).
- **Herfindahl-Hirschman Index (HHI - Sourcing Spend):** **613.43**
  - In supply-chain risk analytics, an HHI $< 1,500$ indicates a **highly diversified and competitive supply base**.
  - Konkan Kernel Traders exhibits zero single-source dependency risk. If any single coastal miller faces a disruption, alternative suppliers in the same regional corridor have immediate fungible capacity.

### 5.3 Regional Supplier Contribution

| Regional Sourcing Corridor | Vendor Count | Consignments | Volume (MT) | Volume Share % | Landed Spend (₹) | Spend Share % | Avg Landed Cost/kg | Avg Lead Time |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Maharashtra (Domestic Konkan/Kolhapur)** | 9 | 153 | 500.66 MT | **53.15%** | ₹ 306,809,037.10 | **52.86%** | ₹ 612.81 | **4.6 Days** |
| **Karnataka (Mangalore Port/Belgaum)** | 6 | 96 | 307.00 MT | **32.59%** | ₹ 189,108,034.50 | **32.58%** | ₹ 615.99 | **6.8 Days** |
| **Goa (Coastal Processing Mills)** | 3 | 45 | 134.25 MT | **14.25%** | ₹ 84,528,665.60 | **14.56%** | ₹ 629.64 | **5.0 Days** |

- **Logistics Lead-Time Insight:** Karnataka port importers exhibit the longest transit duration (**6.8 to 8.8 days**) due to customs container clearance at New Mangalore Port (NMPT) and Western Ghats transit, whereas local Kolhapur and Sangli millers deliver in **2.9 to 3.6 days**.

---

## 6. Pricing & Variance Analysis (PPV Breakdown)

### 6.1 PPV Sign Convention & Accounting Principles

In standard management accounting:
$$\text{PPV per kg} = \text{Actual Base Unit Price} - \text{Standard Cost per kg}$$
$$\text{PPV \%} = \frac{\sum (\text{Actual Base Unit Price} - \text{Standard Cost}) \times \text{Quantity}}{\sum \text{Standard Cost} \times \text{Quantity}} \times 100$$

- **Positive PPV ($+$):** Indicates actual procurement price exceeded standard benchmark cost (**Unfavourable** variance, as higher procurement prices compress gross margins).
- **Negative PPV ($-$):** Indicates actual procurement price was lower than standard cost (**Favourable** variance, generating sourcing savings).
- **Audit Assessment:** Across 300 purchase line items:
  - 228 items (76%) were purchased at a slight premium ($+$ variance).
  - 72 items (24%) were purchased at a discount ($-$ variance).
  - Net 3-year PPV: **+1.66% (+₹ 9.84 / kg)**.
  - While unfavourable, this premium is well within the planned commercial tolerance of $\pm 2.50\%$. It reflects premium sourcing of export-grade whole kernels (W180, W210) during pre-Diwali demand surges.

### 6.2 PPV by Grade Band

| Grade Band | Lines | Volume (MT) | Actual Base Spend (₹) | Standard Spend (₹) | Net PPV (₹) | PPV % | PPV / kg | Governance Assessment |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|---|
| **Premium Whole (W180/W210)** | 42 | 97.13 MT | ₹ 77,201,223.00 | ₹ 75,710,800.00 | +₹ 1,490,423.00 | **+1.97%** | +₹ 15.34 | Unfavourable (Tight supply of jumbo kernels) |
| **Brokens & Splits (JH/JK/LWP)** | 71 | 295.46 MT | ₹ 158,254,797.80 | ₹ 155,317,800.00 | +₹ 2,936,997.80 | **+1.89%** | +₹ 9.94 | Unfavourable (High sweet manufacturer demand) |
| **Standard Whole (W240/W320)** | 61 | 288.70 MT | ₹ 193,850,180.00 | ₹ 190,535,700.00 | +₹ 3,314,480.00 | **+1.74%** | +₹ 11.48 | Unfavourable (Benchmark wholesale trading grade) |
| **Other (SWP/BB/Retail Packs)** | 87 | 185.82 MT | ₹ 96,592,548.80 | ₹ 95,386,900.00 | +₹ 1,205,648.80 | **+1.26%** | +₹ 6.49 | Unfavourable |
| **Economy Whole (W400)** | 39 | 74.80 MT | ₹ 41,836,757.60 | ₹ 41,514,000.00 | +₹ 322,757.60 | **+0.78%** | +₹ 4.31 | Near-Standard (Highly stable procurement) |
| **Total** | **300** | **941.91 MT** | **₹ 567,735,507.20** | **₹ 558,465,200.00** | **+₹ 9,270,307.20** | **+1.66%** | **+₹ 9.84** | **Controlled Variance ($\pm 2.50\%$)** |

---

## 7. Power BI Model & Relationship Verification

### 7.1 Role-Playing Date Architecture (`receipt_date` vs `order_date`)

In `powerbi/model_documentation.md`, the date relationships on `fact_purchase_item` are configured as:
- **Relationship R05 (ACTIVE):** `fact_purchase_item[receipt_date]` $\rightarrow$ `dim_date[calendar_date]` (1 : *).
  - Default financial recognition convention. Any visual or card filtered by the Date Slicer reflects **goods received into warehouse**.
- **Relationship R06 (INACTIVE):** `fact_purchase_item[order_date]` $\rightarrow$ `dim_date[calendar_date]` (1 : *).
  - Procurement commitment date (when PO was released to the vendor).

### 7.2 The Cross-Year Transit Effect

Activating `R06` via `USERELATIONSHIP` reveals a commercially important timing nuance:
- **Late 2024 Cross-Year Orders:** Exactly **3 consignments** (5.72 MT; Landed spend ₹ 3,708,795.20) were ordered in late December 2024 and received at the Kolhapur dock in early January 2025.

| Metric | By Receipt Date (Default Active R05) | By Order Date (Inactive R06 via `USERELATIONSHIP`) | Variance (Timing Shift) |
|---|:---:|:---:|:---:|
| **2023 Landed Spend** | ₹ 203,447,789.60 | ₹ 203,447,789.60 | ₹ 0.00 |
| **2024 Landed Spend** | ₹ 175,102,562.80 | ₹ 178,811,358.00 | **+₹ 3,708,795.20 (+2.12%)** |
| **2025 Landed Spend** | ₹ 201,895,384.80 | ₹ 198,186,589.60 | **-₹ 3,708,795.20 (-1.84%)** |
| **2024 Inward Volume** | 280.70 MT | 286.42 MT | **+5.72 MT** |
| **2025 Inward Volume** | 329.67 MT | 323.95 MT | **-5.72 MT** |

### 7.3 Recommended PO Commitment Measures (Using `USERELATIONSHIP`)

To enable side-by-side comparison of **Committed PO Spend vs. Received GRN Spend** on Page 4:

```dax
/// MEASURE: Landed Spend (by PO Order Date)
/// DEFINITION: Total landed spend evaluated by PO placement date rather than warehouse dock arrival.
/// FORMAT: Currency (`₹#,##0.00`)
Landed Spend (by PO Order Date) = 
CALCULATE(
    [Total Landed Procurement Spend],
    USERELATIONSHIP(fact_purchase_item[order_date], dim_date[calendar_date])
)

/// MEASURE: Purchase Volume MT (by PO Order Date)
/// DEFINITION: Inward volume evaluated by PO placement date.
/// FORMAT: Decimal (`#,##0.00 MT`)
Purchase Volume MT (by PO Order Date) = 
CALCULATE(
    [Total Inward Purchased (MT)],
    USERELATIONSHIP(fact_purchase_item[order_date], dim_date[calendar_date])
)
```

---

## 8. Implementation Sequence & DAX Additions for Page 4

To fully empower Page 4 in Power BI Desktop without altering existing validated measures, the following **5 new DAX measures** should be added to `powerbi/dax_measures.dax` under `Display Folder: 3b. Supplier & Procurement Helpers`:

```dax
// =============================================================================
// DISPLAY FOLDER: 3b. Supplier & Procurement Helpers (Page 4 — Procurement Intelligence)
// =============================================================================

/// MEASURE: Active Suppliers
/// DEFINITION: Total count of active registered supplier profiles in master vendor data.
/// FORMAT: Whole Number (`#,##0`)
/// SQL VALIDATION: SELECT COUNT(*) FROM suppliers WHERE is_active = 1;
Active Suppliers = 
CALCULATE(
    COUNTROWS(dim_supplier),
    dim_supplier[is_active] = TRUE()
)


/// MEASURE: Suppliers with Purchase Transactions
/// DEFINITION: Count of distinct supplier entities with at least one inward consignment in context.
/// FORMAT: Whole Number (`#,##0`)
/// SQL VALIDATION: SELECT COUNT(DISTINCT supplier_id) FROM fact_purchase_item;
Suppliers with Purchase Transactions = 
DISTINCTCOUNT(fact_purchase_item[supplier_id])


/// MEASURE: Purchase Price Variance per kg
/// DEFINITION: Quantity-weighted variance between actual base purchase price and standard benchmark cost per kg. Positive indicates unfavourable cost premium.
/// FORMAT: Currency (`₹#,##0.00 / kg`)
/// SQL VALIDATION: SELECT ROUND(SUM((base_unit_price - standard_cost_inr) * quantity_kg) / SUM(quantity_kg), 2) FROM fact_purchase_item;
Purchase Price Variance per kg = 
VAR ActualBase = [Total Base Procurement Spend]
VAR StandardBase = [Benchmark Standard Spend]
VAR TotalVolume = [Total Inward Purchased (kg)]
RETURN
DIVIDE(ActualBase - StandardBase, TotalVolume, 0)


/// MEASURE: Average Supplier Quality Rating
/// DEFINITION: Volume-weighted average supplier quality score (scale 1.0 to 5.0) based on deliveries in context.
/// FORMAT: Decimal (`0.00`)
/// SQL VALIDATION: SELECT ROUND(SUM(quality_rating * quantity_kg) / SUM(quantity_kg), 2) FROM fact_purchase_item;
Average Supplier Quality Rating = 
DIVIDE(
    SUMX(fact_purchase_item, fact_purchase_item[quality_rating] * fact_purchase_item[quantity_kg]),
    SUM(fact_purchase_item[quantity_kg]),
    0
)


/// MEASURE: Realized Lead Time Days (Receipt Grain)
/// DEFINITION: Consignment-level average transit lead time in days, preventing multi-line receipts from being over-weighted.
/// FORMAT: Decimal (`0.0 Days`)
/// SQL VALIDATION: SELECT ROUND(AVG(rcpt_lead), 1) FROM (SELECT receipt_id, MAX(realized_lead_time_days) AS rcpt_lead FROM fact_purchase_item GROUP BY receipt_id);
Realized Lead Time Days (Receipt Grain) = 
AVERAGEX(
    VALUES(fact_purchase_item[receipt_id]),
    CALCULATE(MAX(fact_purchase_item[realized_lead_time_days]))
)
```

---

## 9. Known Architectural Boundaries & Limitations

1. **Vendor Quality Static Benchmark:** In the current synthetic database, `quality_rating` is defined in `dim_supplier` as an aggregate partner score (range 4.15 to 4.80) that is denormalized onto `fact_purchase_item`. Individual delivery inspection scores (e.g., moisture %, defect %, broken kernel %) are not recorded per consignment.
2. **Payment Cash Leakage Zero Drift:** Every purchase receipt header in `purchase_receipts` is recorded as `payment_status = 'Paid'`. The simulation assumes complete, timely settlement of supplier obligations with zero trade disputes or overdue payables.
3. **Consignment Granularity Realism:** 294 consignments averaging 3.2 MT represents dedicated commercial truckload freight. Attempts to expand purchase lines to 1,000+ would violate commercial wholesale mechanics and artificially distort weight-based freight allocation.
4. **Single Receiving Hub:** All deliveries terminate at the Kolhapur distribution warehouse. Direct drop-shipments from coastal millers to buyers are not modeled.

---

## 10. Audit Sign-Off & Review Status

This methodology audit provides the mathematically verified, certified specification for **Page 4: Procurement & Supplier Intelligence**. All formulas, table relationships, and SQL ground-truth queries stand ready for Power BI Desktop implementation.

**Signed:**  
*Lead Analytics Architect & Quality Auditor*  
*November 11, 2026*

