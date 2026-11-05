# POWER BI SEMANTIC MODEL DOCUMENTATION
## Cashew Trade Intelligence — Konkan Kernel Traders
**Production Star Schema Design, Relationship Topology, Data Ingestion & Governance**

---

> [!NOTE]
> **SYNTHETIC DATA GOVERNANCE DISCLAIMER:**  
> All data in this semantic model is entirely synthetic, deterministic (anchored to `SEED = 42`), and generated for portfolio demonstration purposes. No real commercial entities, customer details, supplier identities, invoices, or proprietary prices are utilized.

---

## 1. Architectural Overview & Design Rationale

The semantic model follows a strict **Kimball Star Schema** pattern optimized for Power BI's VertiPaq tabular columnar engine:
- **No bi-directional cross-filtering:** All relationship cross-filter directions are strictly `Single` (1:*) from Dimensions to Facts. This eliminates ambiguity, avoids circular evaluation paths, and prevents performance degradation.
- **Role-Playing Date Relationships:** `dim_date` acts as the single central date spine. Inactive relationships are established where secondary dates exist (e.g., `due_date`, `order_date`) and activated via DAX `USERELATIONSHIP()`.
- **Pre-Aggregated Periodic Snapshots:** Daily inventory snapshots (`fact_inventory_daily`), monthly stock ageing layers (`fact_stock_age_monthly`), and monthly historical AR snapshots (`fact_ar_aging_monthly`) allow instant visual responsiveness without heavy dynamic multi-million-row state machine scans in DAX.
- **Ex-GST Top-Line Discipline:** All commercial revenue measures operate on `net_taxable_amount` (ex-GST), preserving clean operational gross margin analysis.

---

## 2. Entity-Relationship Topology

```mermaid
erDiagram
    dim_date ||--o{ fact_sales_item : "calendar_date = invoice_date (Active)"
    dim_date ||--o{ fact_sales_item : "calendar_date = due_date (Inactive)"
    dim_date ||--o{ fact_purchase_item : "calendar_date = receipt_date (Active)"
    dim_date ||--o{ fact_purchase_item : "calendar_date = order_date (Inactive)"
    dim_date ||--o{ fact_unmet_demand : "calendar_date = order_date"
    dim_date ||--o{ fact_inventory_daily : "calendar_date = snapshot_date"
    dim_date ||--o{ fact_stock_age_monthly : "calendar_date = month_end_date"
    dim_date ||--o{ fact_ar_aging_monthly : "calendar_date = month_end_date"

    dim_product ||--o{ fact_sales_item : "sku_id = sku_id"
    dim_product ||--o{ fact_purchase_item : "sku_id = sku_id"
    dim_product ||--o{ fact_unmet_demand : "sku_id = sku_id"
    dim_product ||--o{ fact_inventory_daily : "sku_id = sku_id"
    dim_product ||--o{ fact_stock_age_monthly : "sku_id = sku_id"

    dim_customer ||--o{ fact_sales_item : "customer_id = customer_id"
    dim_customer ||--o{ fact_unmet_demand : "customer_id = customer_id"
    dim_customer ||--o{ fact_ar_aging_monthly : "customer_id = customer_id"

    dim_supplier ||--o{ fact_purchase_item : "supplier_id = supplier_id"
    dim_supplier ||--o{ fact_stock_age_monthly : "supplier_id = supplier_id"
```

---

## 3. Relationship Specification Matrix

| Relationship ID | From Table (Fact / Many) | From Column | To Table (Dim / One) | To Column | Cardinality | Cross-Filter | State | Business Intent / Role |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **REL-01** | `fact_sales_item` | `invoice_date` | `dim_date` | `calendar_date` | * : 1 | Single | **Active** | Primary revenue & volume recognition spine |
| **REL-02** | `fact_sales_item` | `due_date` | `dim_date` | `calendar_date` | * : 1 | Single | Inactive | Inactive role for invoice credit maturity analysis |
| **REL-03** | `fact_sales_item` | `sku_id` | `dim_product` | `sku_id` | * : 1 | Single | **Active** | Product grade, packaging, and catalog cost analysis |
| **REL-04** | `fact_sales_item` | `customer_id` | `dim_customer` | `customer_id` | * : 1 | Single | **Active** | Channel, tier, region, and customer slicing |
| **REL-05** | `fact_purchase_item` | `receipt_date` | `dim_date` | `calendar_date` | * : 1 | Single | **Active** | Inward consignment landed spend recognition |
| **REL-06** | `fact_purchase_item` | `order_date` | `dim_date` | `calendar_date` | * : 1 | Single | Inactive | PO placement date for realized lead-time analysis |
| **REL-07** | `fact_purchase_item` | `sku_id` | `dim_product` | `sku_id` | * : 1 | Single | **Active** | Sourcing price variance vs standard cost by SKU |
| **REL-08** | `fact_purchase_item` | `supplier_id` | `dim_supplier` | `supplier_id` | * : 1 | Single | **Active** | Supplier spend, quality rating, and logistics tier |
| **REL-09** | `fact_unmet_demand` | `order_date` | `dim_date` | `calendar_date` | * : 1 | Single | **Active** | Lost sales & fill rate seasonal pattern |
| **REL-10** | `fact_unmet_demand` | `sku_id` | `dim_product` | `sku_id` | * : 1 | Single | **Active** | Stockout incident analysis by grade code |
| **REL-11** | `fact_unmet_demand` | `customer_id` | `dim_customer` | `customer_id` | * : 1 | Single | **Active** | Unfulfilled demand impact by customer tier |
| **REL-12** | `fact_inventory_daily` | `snapshot_date` | `dim_date` | `calendar_date` | * : 1 | Single | **Active** | Daily stock level, safety stock buffer, reorder status |
| **REL-13** | `fact_inventory_daily` | `sku_id` | `dim_product` | `sku_id` | * : 1 | Single | **Active** | Grade-level stockout tracking & inventory value |
| **REL-14** | `fact_stock_age_monthly`| `month_end_date`| `dim_date` | `calendar_date` | * : 1 | Single | **Active** | Month-end physical FIFO layer ageing waterfall |
| **REL-15** | `fact_stock_age_monthly`| `sku_id` | `dim_product` | `sku_id` | * : 1 | Single | **Active** | Aged whole kernel stock monitoring (> 60 days) |
| **REL-16** | `fact_stock_age_monthly`| `supplier_id` | `dim_supplier` | `supplier_id` | * : 1 | Single | **Active** | Supplier batch quality & holding duration |
| **REL-17** | `fact_ar_aging_monthly` | `month_end_date`| `dim_date` | `calendar_date` | * : 1 | Single | **Active** | Reconstructed as-of AR snapshot & aging buckets |
| **REL-18** | `fact_ar_aging_monthly` | `customer_id` | `dim_customer` | `customer_id` | * : 1 | Single | **Active** | Customer-level receivables exposure & overdue ratio |

---

## 4. Table Catalog & Column Specifications

### 4.1 Dimension Tables

#### `dim_date` (1,096 rows | 2023-01-01 to 2025-12-31)
- `calendar_date` (Date, PK): Primary date key. Marked as Date Table in Power BI.
- `year` (Integer): Calendar year (2023, 2024, 2025).
- `quarter_name` (Text): Calendar quarter ("Q1", "Q2", "Q3", "Q4").
- `year_quarter` (Text): Formatted sortable quarter ("2024-Q3").
- `month_number` (Integer): Month index (1–12).
- `month_name` (Text): Full month name ("August"). Sorted by `month_number`.
- `month_year` (Text): Formatted display ("Aug 2024"). Sorted by `year * 100 + month_number`.
- `fiscal_year` (Text): Indian Fiscal Year ("FY 2024-25").
- `fiscal_quarter` (Text): Fiscal quarter ("FQ2").
- `fiscal_month_number` (Integer): April = 1, March = 12.
- `trading_season` (Text): Commercial trade seasonality ("Pre-Festive Stocking", "Festive Peak", "Domestic Wedding Season", "Summer Lean Period").
- `is_festive_peak` (Boolean): Flag for peak festival months (August to October).

#### `dim_product` (14 rows)
- `sku_id` (Text, PK): SKU code identifier (`SKU-W320-BULK`).
- `sku_code` (Text): Commercial shorthand code (`W320-10K`).
- `product_name` (Text): Full trade description.
- `grade_code` (Text): Industry grading standard (`W180`, `W210`, `W240`, `W320`, `W450`, `JH`, `LWP`, etc.).
- `grade_category` (Text): Broad grade category (`Standard White Wholes`, `Premium Wholes`, `Brokens & Splits`).
- `grade_band` (Text): Executive visual grouping (`Premium Whole`, `Standard Whole`, `Economy Whole`, `Brokens & Splits`, `Value-Added Processed`).
- `price_tier` (Text): Value positioning (`High Value`, `Mid Value`, `Economy`).
- `standard_cost_inr` (Decimal): Benchmark procurement standard cost (INR/kg).
- `base_list_price_inr` (Decimal): Official catalog list price (INR/kg).
- `reorder_level_kg` (Decimal): Economic reorder point buffer.
- `safety_stock_kg` (Decimal): Minimum safety stock reserve.

#### `dim_customer` (85 rows)
- `customer_id` (Text, PK): Customer identifier (`CUST-1080`).
- `customer_name` (Text): Registered business legal name.
- `customer_channel` (Text): Trade channel (`Retail Shop`, `Wholesaler / Distributor`, `Bakery / Confectionery`, `Hotel / Restaurant`, `Food Manufacturer`).
- `channel_group` (Text): High-level grouping (`Retail`, `Wholesale`, `Food Service`, `Industrial`).
- `customer_tier` (Text): Credit tier (`Tier 1`, `Tier 2`, `Tier 3`).
- `city` / `district` / `state` / `region` (Text): Geographic hierarchy.
- `gst_supply_type` (Text): Tax regime (`Intra-State` for Maharashtra, `Inter-State` for Goa/Karnataka).
- `credit_limit_inr` (Decimal): Approved commercial credit ceiling.
- `credit_terms_days` (Integer): Contracted payment terms (e.g., 21, 30, 45 days).

#### `dim_supplier` (18 rows)
- `supplier_id` (Text, PK): Supplier identifier (`SUPP-008`).
- `supplier_name` (Text): Processor / import house trade name.
- `supplier_type` (Text): Supplier category (`Domestic Processor - Sindhudurg`, `Port Import House - Mangalore`, etc.).
- `city` / `state` / `region` (Text): Sourcing node geography.
- `quality_rating` (Decimal): Evaluated kernel quality score (1.00 to 5.00).
- `quality_band` (Text): Rating tier (`Preferred`, `Approved`, `Conditional`).
- `lead_time_days` (Integer): Contracted transit lead time.
- `lead_time_band` (Text): Lead-time grouping (`Quick (<= 3d)`, `Standard (4-7d)`, `Long (> 7d)`).

---

### 4.2 Analytical Fact Tables

#### `fact_sales_item` (4,846 rows | Sales Line Grain)
- `invoice_item_id` (Text, PK): Unique sales line key.
- `invoice_id` (Text, FK): Sales invoice header reference.
- `invoice_date` (Date, FK -> `dim_date`): Transaction date.
- `due_date` (Date, FK -> `dim_date`): Credit maturity date.
- `customer_id` (Text, FK -> `dim_customer`): Customer account.
- `sku_id` (Text, FK -> `dim_product`): Product sold.
- `quantity_kg` (Decimal): Physical sales weight in kg.
- `unit_list_price` (Decimal): Catalog price at sale date (₹/kg).
- `gross_amount` (Decimal): Gross sales value before discount (`quantity_kg * unit_list_price`).
- `discount_pct` (Decimal): Trade discount percentage applied (0.00% to 7.00%).
- `discount_amount` (Decimal): Commercial trade concession.
- `net_taxable_amount` (Decimal): **Ex-GST Net Sales Revenue** (`gross_amount - discount_amount`).
- `unit_cost_mac` (Decimal): Capitalized Moving Weighted-Average Cost at moment of dispatch.
- `total_cogs_amount` (Decimal): Cost of Goods Sold (`quantity_kg * unit_cost_mac`).
- `line_gross_profit` (Decimal): Gross Margin Amount (`net_taxable_amount - total_cogs_amount`).
- `gst_amount` (Decimal): Statutory GST collected (CGST+SGST or IGST).

#### `fact_purchase_item` (998 rows | Purchase Inward Line Grain)
- `receipt_item_id` (Text, PK): Unique inward batch item key.
- `receipt_id` (Text, FK): Consignment header reference.
- `receipt_date` (Date, FK -> `dim_date`): Warehouse delivery date.
- `order_date` (Date, FK -> `dim_date`): Sourcing PO placement date.
- `supplier_id` (Text, FK -> `dim_supplier`): Sourcing partner.
- `sku_id` (Text, FK -> `dim_product`): Product received.
- `quantity_kg` (Decimal): Physical inward weight received.
- `base_unit_price` (Decimal): Agreed purchase price before freight/handling (₹/kg).
- `base_amount` (Decimal): Taxable cashew subtotal (`quantity_kg * base_unit_price`).
- `allocated_freight` (Decimal): Weight-allocated transport freight (with residual plug).
- `allocated_handling` (Decimal): Weight-allocated unloading/handling labor (with residual plug).
- `landed_cost_amount` (Decimal): Total Capitalized Spend (`base_amount + freight + handling`).
- `landed_unit_cost` (Decimal): Capitalized inventory valuation rate (`landed_cost_amount / quantity_kg`).
- `gst_amount` (Decimal): Statutory GST paid (5% assessed strictly on `base_amount`).

#### `fact_unmet_demand` (2,621 rows | Lost Sales Event Grain)
- `unmet_id` (Text, PK): Lost sales record identifier.
- `order_date` (Date, FK -> `dim_date`): Attempted order date.
- `customer_id` (Text, FK -> `dim_customer`): Customer placing order.
- `sku_id` (Text, FK -> `dim_product`): Requested cashew grade.
- `requested_qty_kg` (Decimal): Original customer demand in kg.
- `fulfilled_qty_kg` (Decimal): Quantity actually dispatched (0 if total stockout).
- `unmet_qty_kg` (Decimal): Unfulfilled demand weight (`requested - fulfilled`).
- `reason_code` (Text): `STOCKOUT_INSUFFICIENT_STOCK` or `STOCKOUT_ZERO_INVENTORY`.
- `opportunity_revenue_lost` (Decimal): Theoretical revenue foregone at catalog list price.

#### `fact_inventory_daily` (15,344 rows | Daily SKU Snapshot Grain)
- `snapshot_id` (Text, PK): Composite snapshot key (`DATE-SKU`).
- `snapshot_date` (Date, FK -> `dim_date`): Closing snapshot date.
- `sku_id` (Text, FK -> `dim_product`): Product monitored.
- `closing_stock_kg` (Decimal): Physical end-of-day balance.
- `unit_cost_mac` (Decimal): Closing perpetual moving-average unit cost.
- `inventory_value` (Decimal): Closing stock asset balance (`closing_stock_kg * unit_cost_mac`).
- `stockout_flag` (Boolean): 1 if `closing_stock_kg == 0`.
- `under_reorder_flag` (Boolean): 1 if `closing_stock_kg < reorder_level_kg`.

#### `fact_stock_age_monthly` (18 rows | Month-End Physical Layer Grain)
- `layer_id` (Text): Physical FIFO consignment layer identifier.
- `month_end_date` (Date, FK -> `dim_date`): Month-end snapshot date.
- `sku_id` (Text, FK -> `dim_product`): SKU monitored.
- `supplier_id` (Text, FK -> `dim_supplier`): Sourcing partner for this batch.
- `remaining_qty_kg` (Decimal): On-hand unsold batch quantity.
- `layer_age_days` (Integer): Transit-to-snapshot elapsed duration (`month_end_date - receipt_date`).
- `age_bucket` (Text): `0-30 Days`, `31-60 Days`, `61-90 Days`, `91-120 Days`, `Over 120 Days`.
- `is_aged_over_60d` (Integer): 1 if `layer_age_days > 60` (Alert trigger).

#### `fact_ar_aging_monthly` (5,767 rows | Month-End Open Invoice Grain)
- `invoice_id` (Text, FK): Open sales invoice reference.
- `month_end_date` (Date, FK -> `dim_date`): Historical evaluation milestone date.
- `customer_id` (Text, FK -> `dim_customer`): Debtor account.
- `invoice_date` / `due_date` (Date): Invoice timing.
- `total_invoice_amount` (Decimal): Total contractual debt (gross + GST).
- `collected_to_date` (Decimal): Replayed cash settlements received on or before `month_end_date`.
- `open_balance` (Decimal): Reconstructed historical balance (`total_invoice - collected_to_date`).
- `days_past_due` (Integer): Overdue days elapsed (`month_end_date - due_date`).
- `aging_bucket` (Text): `Current (Not Due)`, `1-30 Days Overdue`, `31-60 Days Overdue`, `61-90 Days Overdue`, `Over 90 Days Overdue`.
- `is_overdue` (Integer): 1 if `open_balance > 0` and `days_past_due > 0`.

---

## 5. Data Ingestion & Integration Options

Power BI can ingest this model via two primary pathways:

### Option A: Direct SQLite ODBC Connection (Recommended for live portfolio demo)
1. Install **SQLite ODBC Driver** (standard 64-bit Windows driver).
2. Open Power BI Desktop -> `Get Data` -> `ODBC` -> Connection string: `Driver={SQLite3 ODBC Driver};Database=D:\Cashew_Trade_Intelligence\data\database\cashew_trade.db;`
3. Select the 4 Dimension views (`dim_date`, `dim_product`, `dim_customer`, `dim_supplier`) and the 6 Fact tables/views (`fact_sales_item`, `fact_purchase_item`, `fact_unmet_demand`, `fact_inventory_daily`, `fact_stock_age_monthly`, `fact_ar_aging_monthly`).

### Option B: Cleaned Gold CSV Direct Folder Import (Zero driver dependency)
1. Open Power BI Desktop -> `Get Data` -> `Folder` or `Text/CSV`.
2. Connect directly to `D:\Cashew_Trade_Intelligence\data\clean\`.
3. Ingest:
   - `dim_date.csv`
   - `products.csv` (rename query to `dim_product`)
   - `customers.csv` (rename query to `dim_customer`)
   - `suppliers.csv` (rename query to `dim_supplier`)
   - `sales_invoice_items.csv` + merge `sales_invoices.csv` (or use view query)
   - `purchase_receipt_items.csv` + merge `purchase_receipts.csv`
   - `unfulfilled_orders.csv`
   - `fact_inventory_daily.csv`
   - `inventory_layers.csv`
   - `payment_allocations.csv`

---

## 6. VertiPaq Performance Tuning & Storage Optimization

To maximize Power BI report responsiveness and minimize file footprint:
1. **Remove Unused High-Cardinality Strings:** Text columns such as `contact_person`, `phone_number`, `email`, `gstin`, and `bank_reference` are hidden or excluded from VertiPaq memory.
2. **Proper Data Typing:** Ensure currency and financial amounts are typed as `Fixed Decimal Number` (`Currency` in Power BI), which uses 64-bit integer storage with 4 decimal places, consuming 50% less memory than floating-point `Decimal Number`.
3. **Integer Surrogate Keys:** Date relationships connect on integer `date_key` (`YYYYMMDD`) or native `Date` types rather than formatted strings (`YYYY-MM-DD`).
4. **Column Encoding Optimization:** Low-cardinality descriptive columns (`grade_band`, `customer_tier`, `channel_group`, `aging_bucket`) leverage dictionary compression with minimal memory consumption.

