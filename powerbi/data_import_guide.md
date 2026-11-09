# POWER BI DATA IMPORT & INGESTION GUIDE
## Cashew Trade Intelligence — Konkan Kernel Traders
**Production Data Import Protocols, Schema Mappings & Power Query Specifications**

---

> [!IMPORTANT]
> ### ⚠️ SYNTHETIC DATA GOVERNANCE & PRIVACY DISCLAIMER
> All data files referenced in this guide contain **100% synthetically generated** records anchored to deterministic **`SEED = 42`**.
> Never import proprietary client records or unverified external files into this portfolio project.

---

## 1. Import Workflow Options & Service Refresh Architecture

Power BI Desktop can ingest the Cashew Trade Intelligence analytical data model through three sanctioned pathways:

| Pathway | Source Location | Driver Required | Setup Friction | Recommended For |
| :--- | :--- | :---: | :---: | :--- |
| **Workflow 1 (Primary)** | `data/powerbi_export/*.csv` | **None** | **Lowest (1-Click)** | **Local Power BI Desktop authoring & evaluation (Standard)** |
| **Workflow 2 (Normalized M)** | `data/clean/*.csv` | **None** | Moderate (Power Query) | Advanced ETL & data transformation showcase |
| **Workflow 3 (Database ODBC)**| `data/database/cashew_trade.db` | SQLite ODBC (64-bit) | Moderate (Driver install) | Direct relational database querying demonstration |

> [!TIP]
> **Recommended Approach for Local Modeling:** Use **Workflow 1 (`data/powerbi_export/*.csv`)**. Pre-shaped star-schema CSVs are generated directly from the certified SQLite analytical views. They import with zero M transformations, zero driver dependencies, and automatically align with all 19 DAX measures.

### 1.1 Critical Refresh Governance: Local Desktop vs. Power BI Service Scheduled Refresh
To maintain technical credibility in enterprise data architecture discussions, note the exact boundaries of scheduled cloud refresh:
- **Local Power BI Desktop Operation:** Ingesting local CSV files from `data/powerbi_export/` works seamlessly for local report development, manual refreshes, and portfolio review.
- **Power BI Service (Cloud) Refresh Constraint:** Local CSV files **cannot** be automatically refreshed in Power BI Service on a recurring schedule without additional gateway or cloud-storage infrastructure:
  1. *Option A (On-Premises Data Gateway):* An **On-Premises Data Gateway** (Personal or Standard mode) must be installed and kept online on the host workstation to bridge Power BI Service to local disk paths (`D:\Cashew_Trade_Intelligence\...`).
  2. *Option B (Cloud-Native Storage Sync):* For cloud-to-cloud automated scheduled refresh without a gateway, the CSV files must be published to a cloud container (such as **OneDrive for Business** or **SharePoint Online**) and connected via Power Query `Web.Contents()`.
- *Do not claim that local CSV files automatically support scheduled cloud refresh without one of these configurations.*

---

## 2. Primary Workflow: Star-Schema CSV Ingestion (`data/powerbi_export/`)

The `data/powerbi_export/` directory contains 10 certified CSV datasets matching the exact Kimball star schema:

### 2.1 File Inventory & Table Mapping

| Source File | Target Power BI Table | Table Type | Row Count | Primary Key | Join Key to Date |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `dim_date.csv` | `dim_date` | Conformed Dimension | **1,096** | `calendar_date` | Primary Date Spine |
| `dim_product.csv` | `dim_product` | Conformed Dimension | **14** | `sku_id` | — |
| `dim_customer.csv` | `dim_customer` | Conformed Dimension | **85** | `customer_id` | — |
| `dim_supplier.csv` | `dim_supplier` | Conformed Dimension | **18** | `supplier_id` | — |
| `fact_sales_item.csv` | `fact_sales_item` | Transaction Fact | **5,886** | `invoice_item_id` | `invoice_date` (Active) |
| `fact_purchase_item.csv` | `fact_purchase_item` | Transaction Fact | **300** | `receipt_item_id` | `receipt_date` (Active) |
| `fact_inventory_daily.csv` | `fact_inventory_daily` | Periodic Snapshot | **15,344** | `snapshot_id` | `snapshot_date` (Active) |
| `fact_unmet_demand.csv` | `fact_unmet_demand` | Accumulating Fact | **31** | `unmet_id` | `order_date` (Active) |
| `fact_ar_aging_monthly.csv`| `fact_ar_aging_monthly` | Periodic Snapshot | **5,057** | Composite | `month_end_date` (Active) |
| `fact_stock_age_monthly.csv`| `fact_stock_age_monthly` | Periodic Snapshot | **61** | `layer_id` | `month_end_date` (Active) |

### 2.2 Purchase Volume Verification (300 Lines across 294 Consignments)
- The initial project blueprint anticipated 1,000–2,000 purchase lines based on uncalibrated estimates.
- The actual certified dataset features **294 consignments (GRNs) and 300 line items** totaling **941.91 MT** (₹ 580.45M landed spend).
- **Commercial Rationale:** In the wholesale edible nut trade, incoming procurement from 18 coastal millers and port importers moves via **commercial truckloads averaging 3.2 MT per delivery** (880 kg to 6.9 MT). 294 consignments over 1,096 days represents an intake cadence of **1 delivery every 3.7 days** (~8 deliveries per month), which matches realistic warehouse intake operations for a ~305 MT/year throughput business. Slicing 942 MT into 1,000+ lines would create artificial micro-deliveries, corrupting weight-based freight allocation and inflating the logistics burden ratio (which correctly reflects wholesale reality at 2.24%).

### 2.3 Step-by-Step Import Instructions

1. Launch **Microsoft Power BI Desktop**.
2. Click **`Get data`** $\to$ **`Folder`** $\to$ Browse to:
   ```text
   D:\Cashew_Trade_Intelligence\data\powerbi_export
   ```
   *(Alternatively, click **`Get data`** $\to$ **`Text/CSV`** and load each of the 10 files individually).*
3. In the Power Query Navigator, select each table and click **`Transform Data`**.
4. Confirm column data types as specified in Section 4 of this guide.
5. Click **`Close & Apply`** in the Power Query ribbon.
6. In **Model View**, verify or configure the 18 relationships (16 active, 2 inactive) detailed in `powerbi/model_documentation.md`.

---

## 3. Alternative Workflow A: Normalized Gold CSV Import (`data/clean/`)

If you wish to demonstrate advanced Power Query M-language transformations using the raw normalized Gold CSVs:

### 3.1 Files to Ingest from `data/clean/`:
- `dim_date.csv` $\to$ load directly as `dim_date`
- `products.csv` $\to$ rename to `dim_product`
- `customers.csv` $\to$ rename to `dim_customer`
- `suppliers.csv` $\to$ rename to `dim_supplier`
- `sales_invoice_items.csv` + `sales_invoices.csv` $\to$ merge to create `fact_sales_item`
- `purchase_receipt_items.csv` + `purchase_receipts.csv` $\to$ merge to create `fact_purchase_item`
- `fact_inventory_daily.csv` $\to$ load directly as `fact_inventory_daily`
- `unfulfilled_orders.csv` $\to$ rename to `fact_unmet_demand`

### 3.2 Power Query M Transformation for `fact_sales_item`:
```powerquery
let
    SourceItems = Csv.Document(File.Contents("D:\Cashew_Trade_Intelligence\data\clean\sales_invoice_items.csv"), [Delimiter=",", Columns=12, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromoteHeadersItems = Table.PromoteHeaders(SourceItems, [PromoteAllScalars=true]),
    
    SourceHeaders = Csv.Document(File.Contents("D:\Cashew_Trade_Intelligence\data\clean\sales_invoices.csv"), [Delimiter=",", Columns=18, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromoteHeadersHeaders = Table.PromoteHeaders(SourceHeaders, [PromoteAllScalars=true]),
    SelectHeaderCols = Table.SelectColumns(PromoteHeadersHeaders, {"invoice_id", "customer_id", "invoice_date", "due_date", "payment_terms_days"}),
    
    MergeInvoices = Table.NestedJoin(PromoteHeadersItems, {"invoice_id"}, SelectHeaderCols, {"invoice_id"}, "InvoiceHeader", JoinKind.Inner),
    ExpandHeader = Table.ExpandTableColumn(MergeInvoices, "InvoiceHeader", {"customer_id", "invoice_date", "due_date", "payment_terms_days"}, {"customer_id", "invoice_date", "due_date", "payment_terms_days"}),
    
    SetTypes = Table.TransformColumnTypes(ExpandHeader, {
        {"invoice_item_id", type text},
        {"invoice_id", type text},
        {"sku_id", type text},
        {"customer_id", type text},
        {"invoice_date", type date},
        {"due_date", type date},
        {"payment_terms_days", Int64.Type},
        {"quantity_kg", type number},
        {"unit_list_price", Currency.Type},
        {"gross_amount", Currency.Type},
        {"discount_pct", type number},
        {"discount_amount", Currency.Type},
        {"net_taxable_amount", Currency.Type},
        {"unit_cost_mac", type number},
        {"total_cogs_amount", Currency.Type},
        {"line_gross_profit", Currency.Type},
        {"gst_amount", Currency.Type}
    })
in
    SetTypes
```

---

## 4. Column Data Type & Formatting Standards

To ensure optimal VertiPaq tabular storage and correct DAX evaluation, apply the following data types in Power Query:

### 4.1 Monetary Columns $\to$ `Fixed Decimal Number` (`Currency`)
| Table | Column Names | Format String in Power BI |
| :--- | :--- | :---: |
| `dim_product` | `standard_cost_inr`, `base_list_price_inr` | `₹#,##0.00` |
| `dim_customer` | `credit_limit_inr` | `₹#,##0.00` |
| `fact_sales_item` | `gross_amount`, `discount_amount`, `net_taxable_amount`, `total_cogs_amount`, `line_gross_profit`, `gst_amount` | `₹#,##0.00` |
| `fact_purchase_item` | `base_amount`, `allocated_freight`, `allocated_handling`, `landed_cost_amount`, `gst_amount` | `₹#,##0.00` |
| `fact_inventory_daily` | `inventory_value` | `₹#,##0.00` |
| `fact_ar_aging_monthly`| `total_invoice_amount`, `collected_to_date`, `open_balance` | `₹#,##0.00` |
| `fact_unmet_demand` | `opportunity_revenue_lost` | `₹#,##0.00` |

### 4.2 Physical Quantity Columns $\to$ `Decimal Number`
| Table | Column Names | Format String in Power BI |
| :--- | :--- | :---: |
| `fact_sales_item` | `quantity_kg` | `#,##0.00` |
| `fact_purchase_item` | `quantity_kg` | `#,##0.00` |
| `fact_inventory_daily` | `closing_stock_kg`, `unit_cost_mac` | `#,##0.00` / `#,##0.0000` |
| `fact_unmet_demand` | `requested_qty_kg`, `fulfilled_qty_kg`, `unmet_qty_kg` | `#,##0.00` |
| `fact_stock_age_monthly`| `remaining_qty_kg`, `landed_unit_cost` | `#,##0.00` |

> [!CAUTION]
> ### ⚠️ CRITICAL: Power Query 1,000-Row Type Detection Pitfall (+0.52 kg Discrepancy)
> By default, Power Query's automatic type detector (`#"Changed Type"`) inspects only the **first 1,000 rows** of an imported CSV.
> In `fact_sales_item.csv`, rows 1 through 1,164 are all whole numbers (`100.00`, `200.00`, etc.). The first partial-fill invoice item with fractional kilograms occurs at **row 1,166** (`SINVI-00001166`, with `161.83` kg).
> Consequently, Power Query's default type inference errantly coerces `quantity_kg` to `Int64.Type` (**Whole Number**).
> Coercing to `Int64.Type` rounds the 12 partial-fill decimal rows to the nearest integer, introducing an artificial **+0.52 kg cumulative distortion** (`915,695.00 kg` instead of certified ground truth `915,694.48 kg`).
>
> **Mandatory Action:**
> In Power Query or Power BI Desktop:
> - **Power Query M:** Ensure `{"quantity_kg", type number}` (Decimal Number) or `Double.Type` is used, **NEVER** `Int64.Type`.
> - **Power BI Desktop GUI:** Select `fact_sales_item[quantity_kg]` $\to$ on the **Column Tools** ribbon, set **Data Type** to `Decimal Number`.
> - **Verification:** `SUM(fact_sales_item[quantity_kg])` must evaluate to exact **`915,694.48 kg`** (**`915.69448 MT`**).

### 4.3 Date Columns $\to$ `Date`
| Table | Column Names | Power BI Data Type |
| :--- | :--- | :---: |
| `dim_date` | `calendar_date` | `Date` (Marked as Date Table) |
| `fact_sales_item` | `invoice_date`, `due_date` | `Date` |
| `fact_purchase_item` | `receipt_date`, `order_date` | `Date` |
| `fact_inventory_daily` | `snapshot_date` | `Date` |
| `fact_unmet_demand` | `order_date` | `Date` |
| `fact_ar_aging_monthly`| `month_end_date` | `Date` |
| `fact_stock_age_monthly`| `month_end_date` | `Date` |

---

## 5. Post-Import Verification Protocol

Before authoring visuals or creating DAX measures, execute this 5-point verification in Power BI Desktop to ensure zero ingestion drift:

1. **Row Count Check:**
   - In the **Data View**, verify row counts match the certified database snapshot:
     - `dim_date`: **1,096**
     - `dim_product`: **14**
     - `dim_customer`: **85**
     - `dim_supplier`: **18**
     - `fact_sales_item`: **5,886**
     - `fact_purchase_item`: **300**
     - `fact_inventory_daily`: **15,344**
     - `fact_unmet_demand`: **31**
     - `fact_ar_aging_monthly`: **5,057**
     - `fact_stock_age_monthly`: **61**
2. **Date Table Registration:**
   - In **Model View**, right-click `dim_date` $\to$ **`Mark as date table`** $\to$ Select `calendar_date` as the date column.
3. **Relationship Direction & Cardinality:**
   - Confirm all 18 relationships show `1` on the dimension side, `*` on the fact side, and single directional arrow pointing toward the fact table. Confirm `due_date` (R02) and `order_date` (R06) are marked as Inactive.
4. **Sort By Column:**
   - On `dim_date`, select `month_name` $\to$ click **`Sort by column`** $\to$ select `month_number`.
   - On `dim_date`, select `month_year` $\to$ click **`Sort by column`** $\to$ select `date_key`.
5. **No Revenue Drift Ground-Truth Test:**
   - Create a temporary card with `SUM(fact_sales_item[net_taxable_amount])`.
   - The value must evaluate to the SQL ground truth of **₹ 647,213,951.94** (₹ 647.21M).
6. **No Quantity Drift & Decimal Precision Test:**
   - Create a temporary card with `SUM(fact_sales_item[quantity_kg])`.
   - The value must evaluate to exact **915,694.48 kg** (or **915.69448 MT**).
   - If the card displays `915,695.00 kg`, `quantity_kg` was misclassified as `Whole Number`. Change Data Type to `Decimal Number`.

---
*Certified against SQLite database snapshot `data/database/cashew_trade.db`.*
