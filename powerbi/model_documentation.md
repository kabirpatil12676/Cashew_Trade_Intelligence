# POWER BI SEMANTIC MODEL DOCUMENTATION
## Cashew Trade Intelligence — Konkan Kernel Traders
**Production Star Schema Design, Relationship Topology, Data Ingestion & Governance**

---

> [!IMPORTANT]
> ### ⚠️ SYNTHETIC DATA PRIVACY & GOVERNANCE DISCLOSURE
> All records, customer names, supplier identities, invoices, payments, and financial amounts in this semantic model are **100% synthetically generated** using a deterministic simulation engine anchored to **`SEED = 42`**. No real-world commercial records, proprietary prices, or confidential counterparty details were utilized.

---

## 1. Architectural Overview & Design Rationale

The semantic model follows a pure **Kimball Star Schema** pattern optimized for Microsoft Power BI's VertiPaq tabular columnar engine:

1. **Single-Direction Filtering by Default:** All relationship cross-filter directions are strictly `Single` (1:* from Dimensions to Facts). This completely prevents circular evaluation paths, ambiguous filter propagation, and performance degradation.
2. **Role-Playing Date Architecture:** `dim_date` serves as the enterprise calendar spine. Secondary date relationships (e.g., `due_date` on sales invoices, `order_date` on purchase consignments) are modeled as **inactive relationships**, activated dynamically in DAX measures via `USERELATIONSHIP()`.
3. **Pre-Calculated Periodic Snapshots:**
   - Daily inventory snapshots (`fact_inventory_daily` — 15,344 rows) provide daily on-hand valuation and stockout monitoring.
   - Monthly historical AR snapshots (`fact_ar_aging_monthly` — 5,057 rows) record customer open balances and aging buckets across all 36 month-ends.
   - Monthly physical FIFO layer ageing snapshots (`fact_stock_age_monthly` — 61 rows) track whole-kernel batch duration.
4. **Ex-GST Top-Line Discipline:** All commercial revenue measures evaluate `net_taxable_amount` (ex-GST), isolating statutory tax liabilities (CGST, SGST, IGST) from operational sales and gross margin metrics.
5. **Standardized Units:** All physical product quantities are measured in kilograms (kg) and converted to metric tons (MT) via standard DAX division (`/ 1,000`). All financial figures are denominated in Indian Rupees (INR, ₹).
6. **Refresh Architecture Boundary:** Ingesting local Gold CSV files from `data/powerbi_export/` is architected for local Power BI Desktop modeling and evaluation. Local CSV files do **not** automatically support Power BI Service (cloud) scheduled refresh without either:
   - Installing and configuring an **On-Premises Data Gateway**; or
   - Publishing files to a cloud repository (**OneDrive for Business** / **SharePoint Online**) and connecting via Power Query `Web.Contents()`.

---

## 2. Entity-Relationship Topology

```mermaid
erDiagram
    dim_date ||--o{ fact_sales_item : "calendar_date = invoice_date (Active)"
    dim_date ||--o{ fact_sales_item : "calendar_date = due_date (Inactive)"
    dim_date ||--o{ fact_purchase_item : "calendar_date = receipt_date (Active)"
    dim_date ||--o{ fact_purchase_item : "calendar_date = order_date (Inactive)"
    dim_date ||--o{ fact_unmet_demand : "calendar_date = order_date (Active)"
    dim_date ||--o{ fact_inventory_daily : "calendar_date = snapshot_date (Active)"
    dim_date ||--o{ fact_stock_age_monthly : "calendar_date = month_end_date (Active)"
    dim_date ||--o{ fact_ar_aging_monthly : "calendar_date = month_end_date (Active)"

    dim_product ||--o{ fact_sales_item : "sku_id = sku_id (Active)"
    dim_product ||--o{ fact_purchase_item : "sku_id = sku_id (Active)"
    dim_product ||--o{ fact_unmet_demand : "sku_id = sku_id (Active)"
    dim_product ||--o{ fact_inventory_daily : "sku_id = sku_id (Active)"
    dim_product ||--o{ fact_stock_age_monthly : "sku_id = sku_id (Active)"

    dim_customer ||--o{ fact_sales_item : "customer_id = customer_id (Active)"
    dim_customer ||--o{ fact_unmet_demand : "customer_id = customer_id (Active)"
    dim_customer ||--o{ fact_ar_aging_monthly : "customer_id = customer_id (Active)"

    dim_supplier ||--o{ fact_purchase_item : "supplier_id = supplier_id (Active)"
    dim_supplier ||--o{ fact_stock_age_monthly : "supplier_id = supplier_id (Active)"
```

---

## 3. Relationship Specification Matrix

| Rel ID | Many-Side (Fact Table) | Foreign Key Column | One-Side (Dim Table) | Primary Key Column | Cardinality | Cross-Filter | Active State | Business Function |
| :---: | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **R01** | `fact_sales_item` | `invoice_date` | `dim_date` | `calendar_date` | * : 1 | Single | **Active** | Primary revenue & volume recognition spine |
| **R02** | `fact_sales_item` | `due_date` | `dim_date` | `calendar_date` | * : 1 | Single | Inactive | Credit maturity analysis (`USERELATIONSHIP`) |
| **R03** | `fact_sales_item` | `sku_id` | `dim_product` | `sku_id` | * : 1 | Single | **Active** | Product grade, packaging, and catalog pricing |
| **R04** | `fact_sales_item` | `customer_id` | `dim_customer` | `customer_id` | * : 1 | Single | **Active** | Trade channel, customer tier, and geographic slicing |
| **R05** | `fact_purchase_item` | `receipt_date` | `dim_date` | `calendar_date` | * : 1 | Single | **Active** | Consignment landed spend & delivery recognition |
| **R06** | `fact_purchase_item` | `order_date` | `dim_date` | `calendar_date` | * : 1 | Single | Inactive | PO placement date for lead-time analysis |
| **R07** | `fact_purchase_item` | `sku_id` | `dim_product` | `sku_id` | * : 1 | Single | **Active** | Sourcing price variance vs standard cost by SKU |
| **R08** | `fact_purchase_item` | `supplier_id` | `dim_supplier` | `supplier_id` | * : 1 | Single | **Active** | Supplier spend, quality rating, and lead-time band |
| **R09** | `fact_unmet_demand` | `order_date` | `dim_date` | `calendar_date` | * : 1 | Single | **Active** | Lost sales & fill rate seasonal pattern |
| **R10** | `fact_unmet_demand` | `sku_id` | `dim_product` | `sku_id` | * : 1 | Single | **Active** | Stockout incident analysis by grade code |
| **R11** | `fact_unmet_demand` | `customer_id` | `dim_customer` | `customer_id` | * : 1 | Single | **Active** | Unfulfilled demand impact by customer tier |
| **R12** | `fact_inventory_daily` | `snapshot_date` | `dim_date` | `calendar_date` | * : 1 | Single | **Active** | Daily stock balance, safety stock buffer, reorder status |
| **R13** | `fact_inventory_daily` | `sku_id` | `dim_product` | `sku_id` | * : 1 | Single | **Active** | Grade-level stockout tracking & inventory valuation |
| **R14** | `fact_stock_age_monthly`| `month_end_date`| `dim_date` | `calendar_date` | * : 1 | Single | **Active** | Month-end physical FIFO layer ageing waterfall |
| **R15** | `fact_stock_age_monthly`| `sku_id` | `dim_product` | `sku_id` | * : 1 | Single | **Active** | Aged whole kernel stock monitoring (> 60 days) |
| **R16** | `fact_stock_age_monthly`| `supplier_id` | `dim_supplier` | `supplier_id` | * : 1 | Single | **Active** | Supplier batch quality & holding duration |
| **R17** | `fact_ar_aging_monthly` | `month_end_date`| `dim_date` | `calendar_date` | * : 1 | Single | **Active** | Reconstructed historical AR snapshot & aging buckets |
| **R18** | `fact_ar_aging_monthly` | `customer_id` | `dim_customer` | `customer_id` | * : 1 | Single | **Active** | Customer-level receivables exposure & overdue ratio |

---

## 4. Table Catalog & Grain Specifications

### 4.1 Dimension Tables (Conformed Dimensions)

#### `dim_date` (1,096 rows | 2023-01-01 to 2025-12-31)
- **Grain:** One row per calendar day. Marked as official **Date Table** in Power BI.
- **Key Columns:**
  - `calendar_date` (Date, PK): Primary date join key (`YYYY-MM-DD`).
  - `date_key` (Integer): Surrogate integer key (`YYYYMMDD`).
  - `year` (Integer): Calendar year (2023, 2024, 2025).
  - `quarter_name` (Text): Calendar quarter (`Q1`, `Q2`, `Q3`, `Q4`).
  - `year_quarter` (Text): Formatted quarter (`2024-Q3`).
  - `month_number` (Integer): Month index (1–12).
  - `month_name` (Text): Full month name (`August`). Sorted by `month_number`.
  - `month_year` (Text): Display month (`2024-08`).
  - `fiscal_year` (Text): Indian fiscal year (`FY2024-25`).
  - `fiscal_quarter` (Text): Indian fiscal quarter (`FQ2`).
  - `trading_season` (Text): Commercial trade seasonality (`Festive Peak (Aug-Oct)`, `Wedding Season (Nov-Feb)`, `Summer Lean (May-Jul)`, `Post-Harvest Procurement (Mar-Apr)`).
  - `is_festive_peak` (Integer / Boolean): Flag (1/0) indicating high-volume holiday demand windows.

#### `dim_product` (14 rows)
- **Grain:** One row per finished product SKU.
- **Key Columns:**
  - `sku_id` (Text, PK): SKU identifier (`SKU-W320-BULK`).
  - `sku_code` (Text): Shorthand trade code (`W320-10K`).
  - `product_name` (Text): Commercial description (`W320 Standard White Whole Cashew Kernels 10kg Tin`).
  - `grade_code` (Text): CEPCI grade (`W180`, `W210`, `W240`, `W320`, `W450`, `JH`, `LWP`, `SWP`, `BB`, `ROAST`).
  - `grade_category` (Text): Category (`Standard White Wholes`, `Premium Wholes`, `Brokens & Splits`, `Value-Added Processed`).
  - `grade_band` (Text): Executive visual grouping (`Premium Whole`, `Standard Whole`, `Economy Whole`, `Brokens & Splits`, `Other`).
  - `package_type` (Text): Packaging format (`10kg Vacuum Tin`, `500g Pouch`, `250g Pouch`).
  - `unit_weight_kg` (Decimal): Unit packaging weight in kilograms (10.0, 0.5, 0.25).
  - `standard_cost_inr` (Fixed Decimal / Currency): Standard baseline inventory unit cost.
  - `base_list_price_inr` (Fixed Decimal / Currency): Official wholesale catalog price per unit.

#### `dim_customer` (85 rows)
- **Grain:** One row per active customer account.
- **Key Columns:**
  - `customer_id` (Text, PK): Customer identifier (`CUST-1001`).
  - `customer_name` (Text): Commercial business name.
  - `customer_channel` (Text): Trade channel (`Wholesale & APMC Stockists`, `Sweet & Bakery Chains`, `Modern Retail & Supermarkets`, `Food & Snack Manufacturers`, `Hotels, Restaurants & Caterers (HoReCa)`).
  - `channel_group` (Text): Strategic grouping (`Wholesale`, `Retail`, `Food Service`, `Manufacturing`).
  - `customer_tier` (Text): Credit rating tier (`Tier 1 - Prime`, `Tier 2 - Standard`, `Tier 3 - Monitored`).
  - `city` (Text): Normalized city name.
  - `state` (Text): Geographic territory (`Maharashtra`, `Goa`, `Karnataka`, `Gujarat`).
  - `credit_limit_inr` (Fixed Decimal / Currency): Approved maximum receivables exposure.
  - `contracted_terms_days` (Integer): Agreed credit term window (21, 30, 45 days).

#### `dim_supplier` (18 rows)
- **Grain:** One row per approved cashew processing mill or port importer.
- **Key Columns:**
  - `supplier_id` (Text, PK): Supplier identifier (`SUPP-101`).
  - `supplier_name` (Text): Vendor trading entity name.
  - `supplier_type` (Text): Partner category (`Domestic Processor (Konkan)`, `Port Importer (Mangalore/Goa)`).
  - `origin_region` (Text): Geographical sourcing hub (`Sindhudurg`, `Ratnagiri`, `Mangalore`, `Goa`).
  - `quality_rating` (Decimal): Historic inspection score (3.8 to 5.0).
  - `quality_band` (Text): Quality tier (`Preferred (4.5+)`, `Approved (4.0-4.4)`, `Conditional (<4.0)`).
  - `lead_time_days` (Integer): Standard replenishment lead time in days.
  - `lead_time_band` (Text): Lead-time tier (`Quick (<=3d)`, `Standard (4-7d)`, `Long (>7d)`).

---

### 4.2 Fact Tables

#### `fact_sales_item` (5,886 rows | Grain: Sales Invoice Line Item)
- **Grain:** One row per product line item on every issued sales invoice.
- **Key Metrics & Columns:**
  - `invoice_item_id` (Text, PK): Unique sales line key.
  - `invoice_id` (Text, FK): Invoice header reference.
  - `invoice_date` (Date, FK -> `dim_date`): Sales issuance date (Active date join).
  - `due_date` (Date, FK -> `dim_date`): Payment maturity date (Inactive date join).
  - `customer_id` (Text, FK -> `dim_customer`): Purchasing customer.
  - `sku_id` (Text, FK -> `dim_product`): Product sold.
  - `quantity_kg` (Decimal): Net sales weight dispatched in kilograms.
  - `gross_amount` (Fixed Decimal / Currency): Catalog sales subtotal before discount (`quantity_kg * unit_list_price`).
  - `discount_amount` (Fixed Decimal / Currency): Commercial trade discount granted.
  - `net_taxable_amount` (Fixed Decimal / Currency): **Ex-GST Commercial Revenue** (`gross_amount - discount_amount`).
  - `unit_cost_mac` (Decimal): Perpetual Moving Weighted-Average Cost at moment of shipment.
  - `total_cogs_amount` (Fixed Decimal / Currency): Cost of Goods Sold (`quantity_kg * unit_cost_mac`).
  - `line_gross_profit` (Fixed Decimal / Currency): Gross trading margin (`net_taxable_amount - total_cogs_amount`).
  - `gst_amount` (Fixed Decimal / Currency): Statutory GST collected (5% CGST+SGST or IGST).

#### `fact_purchase_item` (300 rows | Grain: Purchase Receipt Line Item)
- **Grain:** One row per product consignment batch received into the warehouse (294 consignments, 300 line items).
- **Design Volume Note:** Sourcing 941.91 MT across 294 consignments (average 3.2 MT per truckload) represents the authentic commercial reality of wholesale cashew trading. Inward procurement is conducted in dedicated truckload deliveries from coastal millers and port importers, resulting in ~8 deliveries per month. Preserving 300 lines maintains valid weight-based freight allocation (2.24% logistics burden).
- **Key Metrics & Columns:**
  - `receipt_item_id` (Text, PK): Unique inward receipt item key.
  - `receipt_id` (Text, FK): Inward consignment GRN reference.
  - `receipt_date` (Date, FK -> `dim_date`): Warehouse receipt date (Active date join).
  - `order_date` (Date, FK -> `dim_date`): PO order placement date (Inactive date join).
  - `supplier_id` (Text, FK -> `dim_supplier`): Sourcing partner.
  - `sku_id` (Text, FK -> `dim_product`): Product received.
  - `quantity_kg` (Decimal): Inward physical weight received in kilograms.
  - `base_amount` (Fixed Decimal / Currency): Raw cashew purchase subtotal (`quantity_kg * base_unit_price`).
  - `allocated_freight` (Fixed Decimal / Currency): Weight-allocated transport freight (with residual plug).
  - `allocated_handling` (Fixed Decimal / Currency): Weight-allocated unloading labor (with residual plug).
  - `landed_cost_amount` (Fixed Decimal / Currency): Total capitalized spend (`base_amount + freight + handling`).
  - `landed_unit_cost` (Decimal): Inward unit landed cost rate (₹/kg).
  - `ppv_per_kg` (Decimal): Purchase price variance vs standard cost (`base_unit_price - standard_cost_inr`).
  - `realized_lead_time_days` (Integer): Actual elapsed transit duration (`receipt_date - order_date`).

#### `fact_inventory_daily` (15,344 rows | Grain: Daily SKU Snapshot)
- **Grain:** One row per product SKU per calendar day across all 1,096 days (14 SKUs × 1,096 days).
- **Key Metrics & Columns:**
  - `snapshot_id` (Text, PK): Composite key (`YYYYMMDD-SKU`).
  - `snapshot_date` (Date, FK -> `dim_date`): EOD snapshot date.
  - `sku_id` (Text, FK -> `dim_product`): Product monitored.
  - `closing_stock_kg` (Decimal): Physical EOD stock balance in kilograms.
  - `unit_cost_mac` (Decimal): Perpetual moving-average cost rate at EOD.
  - `inventory_value` (Fixed Decimal / Currency): Capitalized stock asset valuation (`closing_stock_kg * unit_cost_mac`).
  - `stockout_flag` (Integer): 1 if `closing_stock_kg == 0`.
  - `under_reorder_flag` (Integer): 1 if `closing_stock_kg < reorder_level_kg`.

#### `fact_unmet_demand` (31 rows | Grain: Unfulfilled Order Event)
- **Grain:** One row per customer order that could not be fully fulfilled due to stock shortages.
- **Key Metrics & Columns:**
  - `unmet_id` (Text, PK): Lost sales incident identifier.
  - `order_date` (Date, FK -> `dim_date`): Order attempt date.
  - `customer_id` (Text, FK -> `dim_customer`): Ordering customer.
  - `sku_id` (Text, FK -> `dim_product`): Requested SKU.
  - `requested_qty_kg` (Decimal): Customer order demand in kg.
  - `fulfilled_qty_kg` (Decimal): Weight actually dispatched (0 if complete stockout).
  - `unmet_qty_kg` (Decimal): Unfulfilled demand weight in kg (`requested - fulfilled`).
  - `opportunity_revenue_lost` (Fixed Decimal / Currency): Theoretical lost revenue at list price.

#### `fact_ar_aging_monthly` (5,057 rows | Grain: Month-End Open Invoice Snapshot)
- **Grain:** One row per sales invoice with an outstanding balance at each of the 36 month-end milestones.
- **Key Metrics & Columns:**
  - `invoice_id` (Text, FK): Open sales invoice reference.
  - `month_end_date` (Date, FK -> `dim_date`): Historical valuation milestone date.
  - `customer_id` (Text, FK -> `dim_customer`): Debtor account.
  - `total_invoice_amount` (Fixed Decimal / Currency): Total invoiced debt (gross + GST).
  - `collected_to_date` (Fixed Decimal / Currency): Cumulative cash remittances applied on/before `month_end_date`.
  - `open_balance` (Fixed Decimal / Currency): Historical unpaid balance (`total_invoice - collected_to_date`).
  - `days_past_due` (Integer): Elapsed days past contracted credit maturity date.
  - `aging_bucket` (Text): Waterfall bracket (`Current (Not Due)`, `1-30 Days Overdue`, `31-60 Days Overdue`, `61-90 Days Overdue`, `Over 90 Days Overdue`).
  - `is_overdue` (Integer): 1 if `days_past_due > 0` and `open_balance > 0`.

#### `fact_stock_age_monthly` (61 rows | Grain: Month-End Physical FIFO Layer)
- **Grain:** One row per remaining inward consignment layer on hand at month-end.
- **Key Metrics & Columns:**
  - `layer_id` (Text, PK): Consignment layer identifier.
  - `month_end_date` (Date, FK -> `dim_date`): Snapshot milestone date.
  - `sku_id` (Text, FK -> `dim_product`): Product monitored.
  - `supplier_id` (Text, FK -> `dim_supplier`): Sourcing vendor.
  - `remaining_qty_kg` (Decimal): Physical unsold layer quantity.
  - `layer_age_days` (Integer): Elapsed days since receipt (`month_end_date - receipt_date`).
  - `age_bucket` (Text): Age tier (`0-30 Days`, `31-60 Days`, `61-90 Days`, `Over 90 Days`).
  - `is_aged_over_60d` (Integer): 1 if `layer_age_days > 60` (Quality / staleness alert).

---

## 5. VertiPaq Performance Tuning & Optimization

To maximize Power BI report responsiveness and minimize memory consumption:

1. **Fixed Decimal Currency Formatting:** All monetary columns (`net_taxable_amount`, `gross_amount`, `total_cogs_amount`, `landed_cost_amount`, `open_balance`, `inventory_value`) are typed as `Fixed Decimal Number` (`Currency`). VertiPaq stores fixed decimals as 64-bit integers with 4 decimal places, reducing memory usage by ~50% compared to floating-point decimals.
2. **Cardinality Management:** Unnecessary high-cardinality descriptive strings (e.g., `phone_number`, `email`, `gstin`, `reference_number`) are omitted from analytical tables or hidden from report view.
3. **Column Encoding:** Low-cardinality categorical fields (`customer_channel`, `customer_tier`, `grade_band`, `aging_bucket`, `trading_season`) utilize dictionary encoding for sub-millisecond visual slicing.
4. **Pre-Aggregated Snapshots:** By storing month-end AR and daily inventory balances in dedicated snapshot facts, DAX measures avoid costly table-scanning iterators over multi-year transactional ledgers.

---

## 6. Multi-Tier Validation Framework & Audit Governance

To ensure uncompromising analytical credibility, this project enforces a **4-tier validation framework**:

| Validation Tier | Scope & Execution Mechanism | Completion Status | Deliverable Artifact |
| :--- | :--- | :---: | :--- |
| **Tier 1: SQL Ground-Truth Reconciliation** | Standalone ANSI SQL queries executed directly in SQLite (`cashew_trade.db`) across all dimensions, years, channels, and milestones. | **COMPLETED & CERTIFIED** | [`powerbi/dashboard_validation.md`](dashboard_validation.md) |
| **Tier 2: DAX Measure Logic & Syntax Audit** | Formal review of all 19 KPI formulas for safe-division guards (`DIVIDE(..., ..., 0)`), exact column bindings, and `USERELATIONSHIP` activations. | **COMPLETED & AUDITED** | [`powerbi/dax_measures.dax`](dax_measures.dax) |
| **Tier 3: Power BI Desktop Runtime Execution** | Hands-on authoring in Power BI Desktop by the BI analyst. Measures must evaluate to the pre-calculated Tier 1 target benchmarks. | **PENDING AUTHORING** | Report build using [`powerbi_implementation_checklist.md`](powerbi_implementation_checklist.md) |
| **Tier 4: Canvas Visual & Slicer Quality Control** | Verification of cross-filtering, drill-through, and card formatting in the live Power BI Desktop interface. | **PENDING REPORT ASSEMBLY** | Visual layout following [`dashboard_design_specification.md`](dashboard_design_specification.md) |

---
*Semantic model documentation certified against Konkan Kernel Traders SQLite database snapshot.*
