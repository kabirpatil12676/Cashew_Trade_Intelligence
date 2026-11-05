# Power BI Implementation Checklist
## Cashew Trade Intelligence — Konkan Kernel Traders

> [!IMPORTANT]
> **No `.pbix` file is included or simulated in this repository.**
> This checklist provides exact, step-by-step instructions for a practitioner to build the Power BI report from the included data sources.
> All 19 DAX measures are verified and production-ready in `dax_measures.dax`.

---

## Overview

| Item | Detail |
|:---|:---|
| **Report Name** | Cashew Trade Intelligence — Executive Analytics Dashboard |
| **Data Source** | `data/database/cashew_trade.db` (SQLite) or `data/clean/` CSVs |
| **Report Pages** | 5 |
| **DAX Measures** | 19 KPI Measures + 12 Supporting Measures |
| **Tables in Model** | 10 (5 dim + 4 fact + 1 supplemental) |

---

## Phase A: Data Connection Setup

### Option 1: Connect via SQLite ODBC (Recommended)

1. Install the **SQLite3 ODBC Driver** from http://www.ch-werner.de/sqliteodbc/
2. Open **Power BI Desktop** → `Get Data` → `ODBC`
3. Under DSN, choose the installed SQLite driver and browse to:
   ```
   data/database/cashew_trade.db
   ```
4. Import the following views and tables (all pre-built by `run_phase2.py`):
   - `dim_product`
   - `dim_customer`
   - `dim_supplier`
   - `dim_date`
   - `fact_sales_item`
   - `fact_purchase_item`
   - `fact_unmet_demand`
   - `fact_inventory_daily`
   - `fact_ar_aging_monthly`
   - `fact_stock_age_monthly`

### Option 2: Connect via CSV Files (Alternative)

If ODBC is unavailable:
1. `Get Data` → `Text/CSV`
2. Load from `data/clean/`:
   - `products.csv`, `customers.csv`, `suppliers.csv`, `dim_date.csv`
   - `sales_invoices.csv`, `sales_invoice_items.csv`
   - `purchase_receipts.csv`, `purchase_receipt_items.csv`
   - `fact_inventory_daily.csv`, `unfulfilled_orders.csv`
3. The star-schema views must be recreated as Power Query M-language transformations.

---

## Phase B: Data Model Relationships

Set the following relationships in the **Model View** (`Manage Relationships`):

| From Table | From Column | To Table | To Column | Cardinality | Filter Direction |
|:---|:---|:---|:---|:---:|:---:|
| `fact_sales_item` | `sku_id` | `dim_product` | `sku_id` | Many → One | Single |
| `fact_sales_item` | `customer_id` | `dim_customer` | `customer_id` | Many → One | Single |
| `fact_sales_item` | `invoice_date` | `dim_date` | `calendar_date` | Many → One | Single |
| `fact_purchase_item` | `sku_id` | `dim_product` | `sku_id` | Many → One | Single |
| `fact_purchase_item` | `supplier_id` | `dim_supplier` | `supplier_id` | Many → One | Single |
| `fact_purchase_item` | `receipt_date` | `dim_date` | `calendar_date` | Many → One | Single |
| `fact_inventory_daily` | `sku_id` | `dim_product` | `sku_id` | Many → One | Single |
| `fact_inventory_daily` | `snapshot_date` | `dim_date` | `calendar_date` | Many → One | Single |
| `fact_unmet_demand` | `sku_id` | `dim_product` | `sku_id` | Many → One | Single |
| `fact_unmet_demand` | `customer_id` | `dim_customer` | `customer_id` | Many → One | Single |
| `fact_ar_aging_monthly` | `customer_id` | `dim_customer` | `customer_id` | Many → One | Single |
| `fact_ar_aging_monthly` | `month_end_date` | `dim_date` | `calendar_date` | Many → One | Single |
| `fact_stock_age_monthly` | `sku_id` | `dim_product` | `sku_id` | Many → One | Single |
| `fact_stock_age_monthly` | `month_end_date` | `dim_date` | `calendar_date` | Many → One | Single |

> [!TIP]
> Mark `dim_date[calendar_date]` as the **Date Table** (right-click → Mark as Date Table).

---

## Phase C: Create Measure Table

1. In the **Fields** pane → right-click any table → `New Table`
2. Create a blank DAX table: `Measures = {0}`
3. This becomes the container for all 19 KPI measures.
4. Right-click `Measures` → `New Measure`
5. Copy-paste each measure from [`dax_measures.dax`](dax_measures.dax)

### DAX Measure Organization

| Display Folder | Measures | Count |
|:---|:---|:---:|
| 1. Sales & Revenue | Net Sales Revenue, Total Volume Sold, ASP, AOV, YoY Growth | 9 |
| 2. Profitability | COGS, Gross Profit, Gross Margin %, Gross Profit/kg | 5 |
| 3. Procurement | Landed Spend, Logistics Burden %, PPV %, Average Lead Time | 7 |
| 4. Inventory | Inventory Turnover, DSI, Stockout Rate, Fill Rate, Opportunity Lost | 8 |
| 5. AR & Cash Flow | Open AR, Overdue AR, DSO, Overdue Ratio, CEI | 7 |

> [!IMPORTANT]
> All measures use `DIVIDE(..., ..., 0)` or `DIVIDE(..., ..., BLANK())` to prevent division-by-zero errors.
> Verify this in `dax_measures.dax` before pasting.

---

## Phase D: Dashboard Pages (5 Pages)

### Page 1: Executive Overview
**Purpose:** C-suite KPI scorecard for the trading business.

| Visual Type | Fields | Notes |
|:---|:---|:---|
| Card | Net Sales Revenue | Formatted as ₹ Crores |
| Card | Total Volume Sold (MT) | Formatted as MT |
| Card | Gross Margin % | Formatted as % |
| Card | Order Fill Rate % | Formatted as % |
| Card | Days Sales Outstanding | Formatted as Days |
| Bar Chart | Net Sales Revenue by Year | `dim_date[year]` on X-axis |
| Line Chart | Gross Margin % by Month | `dim_date[month_year]` on X-axis |
| Slicer | `dim_date[year]` | Multi-select |

### Page 2: Sales & Commercial Analysis
**Purpose:** Revenue decomposition, channel mix, top customer performance.

| Visual Type | Fields | Notes |
|:---|:---|:---|
| Matrix | Net Revenue, Volume, GP% | Rows: `dim_customer[customer_channel]` |
| Stacked Bar | Volume by Grade Code | `dim_product[sku_code]` |
| Table | Top 15 Customers | Customer Name, Revenue, GP, GP% |
| Map/Clustered Bar | Revenue by State | `dim_customer[state]` |
| Line Chart | Monthly Revenue Trend | 3-year seasonality |
| Slicer | `dim_product[grade_category]` | Grade category filter |

### Page 3: Procurement & Supplier Intelligence
**Purpose:** Landed cost economics, supplier PPV, logistics burden.

| Visual Type | Fields | Notes |
|:---|:---|:---|
| Card | Total Landed Procurement Spend | ₹ format |
| Card | Logistics Burden % | Benchmark: 1.80%–2.50% |
| Card | Average Lead Time Days | |
| Card | PPV % | +/– vs standard cost |
| Scatter Chart | Supplier PPV % vs Quality Rating | Bubble size = spend |
| Bar Chart | Procurement Spend by Supplier | Top 10 by spend |
| Table | SKU Standard vs Actual Cost | Variance analysis |
| Slicer | `dim_supplier[supplier_type]` | |

### Page 4: Inventory & Service Level
**Purpose:** Daily inventory valuation, stockout analysis, fill rate.

| Visual Type | Fields | Notes |
|:---|:---|:---|
| Card | Order Fill Rate % | Target ≥ 95% |
| Card | Unfulfilled Demand (MT) | Base Case |
| Card | Annualized Inventory Turnover | |
| Card | Days Sales of Inventory | |
| Line Area Chart | Daily Inventory Valuation | 1,096-day trend |
| Bar Chart | Unmet Demand by SKU | `fact_unmet_demand` |
| Table | Stress Test vs Base Case | Manual table or DAX |
| Slicer | `dim_date[trading_season]` | Festive / Normal |

### Page 5: Accounts Receivable & Collections
**Purpose:** DSO trajectory, aging waterfall, overdue customer analysis.

| Visual Type | Fields | Notes |
|:---|:---|:---|
| Card | As-Of Open AR | Filtered to last selected month |
| Card | Overdue AR Ratio % | Target < 15% |
| Card | Days Sales Outstanding | Target 28–35 days |
| Card | Collection Efficiency Index % | Target 85%–92% |
| Waterfall/Stacked Bar | AR Aging Waterfall | Current / 1-30 / 31-60 / 61-90 / >90 |
| Line Chart | Historical Open AR Trend | 36-month replay |
| Table | Top 15 Delinquent Accounts | Customer, Overdue ₹, DPD |
| Slicer | `dim_date[month_year]` | Month-end snapshot selector |

---

## Phase E: Formatting & Professionalism

1. **Color Palette:** Use Navy (#1F4E78) as primary, Red (#C00000) for alerts, Green (#276A3C) for targets.
2. **Canvas Theme:** Import a custom JSON theme or use `Office` as the base.
3. **Synthetic Data Disclosure:** Add a text box on every page:
   > "⚠️ All data is 100% synthetically generated (SEED=42) for portfolio demonstration purposes only. No real company, supplier, or customer data is represented."
4. **Tooltips:** Configure custom tooltips for the inventory and AR charts.
5. **Page Navigation:** Add page navigation buttons in a consistent header bar.
6. **Bookmarks:** Create `Base Case` and `Stress Test` bookmarks for the inventory page.

---

## Phase F: Validation Checklist (Pre-Publication)

Before publishing to Power BI Service, verify:

- [ ] `dim_date` marked as Date Table
- [ ] All 14 relationships active (no inactive/broken)
- [ ] All 19 DAX measures return expected values when no slicer is active
- [ ] `Net Sales Revenue` total = ₹647,213,951.94 (3-year base)
- [ ] `Gross Margin %` = ~12.78% (3-year blended)
- [ ] `Order Fill Rate %` = 99.31% (3-year base)
- [ ] `Average Order Value` = ₹209,116 (3-year blended)
- [ ] `Days Sales Outstanding` = 57.6 days (at 2024-12-31)
- [ ] No circular dependency errors in DAX
- [ ] All visuals respond correctly to `dim_date[year]` slicer

---

> [!NOTE]
> The SQLite ODBC approach is best for a local demo. For publishing to Power BI Service (cloud), import mode with CSV files is simpler since SQLite files cannot be gateway-refreshed without custom configuration.
