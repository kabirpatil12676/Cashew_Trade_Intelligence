# POWER BI DATA IMPORT & INGESTION GUIDE
## Cashew Trade Intelligence — Konkan Kernel Traders
**Production Data Import Protocols, Schema Mappings & Power Query Specifications**

---

> [!IMPORTANT]
> ### ⚠️ SYNTHETIC DATA GOVERNANCE DISCLAIMER
> All data files referenced in this guide contain **100% synthetically generated** data (SEED = 42).
> Never import proprietary client records or unverified external files into this portfolio project.

---

## 1. Import Workflow Options Overview

Power BI Desktop can ingest the Cashew Trade Intelligence analytical data model through three sanctioned pathways:

| Pathway | Source Location | Driver Required | Setup Friction | Recommended For |
| :--- | :--- | :---: | :---: | :--- |
| **Workflow 1 (Primary)** | `data/powerbi_export/*.csv` | **None** | **Lowest (1-Click)** | **All users & portfolio evaluation (Standard)** |
| **Workflow 2 (Normalized M)** | `data/clean/*.csv` | **None** | Moderate (Power Query) | Advanced ETL & data transformation showcase |
| **Workflow 3 (Database ODBC)**| `data/database/cashew_trade.db` | SQLite ODBC (64-bit) | Moderate (Driver install) | Live database connectivity demonstration |

> [!TIP]
> **Recommended Approach:** Use **Workflow 1 (`data/powerbi_export/*.csv`)**. Pre-shaped star-schema CSVs are generated directly from the certified SQLite analytical views. They import with zero M transformations, zero driver dependencies, and automatically align with all 19 DAX measures.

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

### 2.2 Step-by-Step Import Instructions

1. Launch **Microsoft Power BI Desktop**.
2. Click **`Get data`** $\to$ **`Folder`** $\to$ Browse to:
   ```text
   D:\Cashew_Trade_Intelligence\data\powerbi_export
   ```
   *(Alternatively, click **`Get data`** $\to$ **`Text/CSV`** and load each of the 10 files individually).*
3. In the Power Query Navigator, select each table and click **`Transform Data`**.
4. Confirm column data types as specified in Section 4 of this guide.
5. Click **`Close & Apply`** in the Power Query ribbon.
6. In **Model View**, verify or configure the 14 relationships detailed in `powerbi/model_documentation.md`.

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

Before authoring visuals or creating DAX measures, execute this 5-point verification in Power BI Desktop:

1. **Row Count Check:**
   - In the **Data View**, verify row counts match the certified numbers:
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
3. **Relationship Direction:**
   - Confirm all 14 relationships show `1` on the dimension side, `*` on the fact side, and single directional arrow pointing toward the fact table.
4. **Sort By Column:**
   - On `dim_date`, select `month_name` $\to$ click **`Sort by column`** $\to$ select `month_number`.
   - On `dim_date`, select `month_year` $\to$ click **`Sort by column`** $\to$ select `date_key`.
5. **No Synthetic Drift:**
   - Create a simple card with `SUM(fact_sales_item[net_taxable_amount])`.
   - The value must evaluate to **₹ 647,213,951.94** (₹ 647.21M).
