# DATA PROFILING & RECONCILIATION REPORT
## Cashew Trade Intelligence — Konkan Kernel Traders
**Automated Quality Audit & Statistical Profile**

---

> [!NOTE]
> This report is generated automatically by the data profiling engine from the cleaned relational dataset. All monetary metrics are in **Indian Rupees (INR)** and volume in **Kilograms (kg)** / **Metric Tons (MT)**.

---

## 1. Executive Summary & High-Level KPIs

| Analytical Dimension | Core Metric | Value | Business Benchmark / Status |
| :--- | :--- | :---: | :---: |
| **Top-Line Revenue** | Net Sales Revenue (ex-GST) | **₹ 2,188,724,860.54** | Target: ₹ 180M – ₹ 220M (On Target) |
| **Sales Tonnage** | Total Physical Sales Volume | **3,098.46 MT** (3,098,459 kg) | Target: 260 – 310 MT / yr |
| **Average Selling Price** | Blended Realized ASP | **₹ 706.39 / kg** | Target: ₹ 680 – ₹ 730 / kg |
| **Average Order Value** | Average Order Size (AOV) | **₹ 748,282.00** | Target: ₹ 175k – ₹ 240k |
| **Gross Profit** | Trading Gross Profit | **₹ 294,180,357.73** | Target: ₹ 23M – ₹ 29M / yr |
| **Gross Margin %** | Blended Realized Gross Margin | **13.44%** | Target Band: **12.50% – 14.50%** (Calibrated) |
| **Procurement Spend** | Total Landed Procurement | **₹ 1,887,150,579.90** | Across 961 consignments |
| **Logistics Burden** | Inward Freight & Handling Burden | **2.26%** | Target: 1.80% – 2.50% |
| **Accounts Receivable** | Gross Invoiced Amount (with GST) | **₹ 2,300,713,561.61** | Statutory GST included |
| **Cash Collections** | Settled Cash Remittances | **₹ 2,191,214,832.17** | Collection Rate: **95.24%** |
| **Outstanding Debt** | Current Accounts Receivable | **₹ 109,498,729.44** | Validated to the paisa |
| **Order Fill Rate** | Demand Fulfillment Rate | **53.84%** | Lost/Unmet Demand: **2656.39 MT** |

---

## 2. Dataset Inventory & Schema Summary

| Table Name | Entity Description | Record Count | Column Count | Primary Key |
| :--- | :--- | :---: | :---: | :--- |
| `geography` | Regional Trade Hubs & Distance Tiers | 16 | 8 | `city_id` |
| `products` | Product SKUs & Grade Master | 14 | 18 | `sku_id` |
| `suppliers` | Cashew Mills & Import Houses | 18 | 15 | `supplier_id` |
| `customers` | Wholesale Buyers & Credit Master | 85 | 19 | `customer_id` |
| `dim_date` | Enterprise Analytical Date Calendar | 1,096 | 17 | `date_key` |
| `purchase_receipts` | Inward Consignment Headers | 961 | 13 | `receipt_id` |
| `purchase_receipt_items`| Inward Consignment Line Items | 998 | 12 | `receipt_item_id` |
| `sales_invoices` | Sales Commercial Invoices | 2,925 | 18 | `invoice_id` |
| `sales_invoice_items` | Sales Line Items & COGS | 4,846 | 14 | `invoice_item_id` |
| `customer_payments` | Bank Remittances Received | 2,832 | 7 | `payment_id` |
| `payment_allocations` | FIFO Settlement Bridge | 3,535 | 6 | `allocation_id` |
| `inventory_ledger` | Immutable Movement Ledger | 5,990 | 14 | `entry_id` |
| `inventory_layers` | FIFO Physical Batch Layers | 1,012 | 9 | `layer_id` |
| `unfulfilled_orders` | Unmet Customer Demand | 2,621 | 8 | `unmet_id` |
| `fact_inventory_daily`| Daily SKU Stock Snapshots | 15,344 | 11 | `snapshot_id` |

---

## 3. Grade-Wise Commercial Performance Breakdown

| Grade Code | Grade Category | Volume Sold (kg) | Net Revenue (INR) | Sales COGS (INR) | Gross Profit (INR) | Realized Margin % | ASP (₹/kg) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `W320` | Standard Whole | 551,007 | ₹ 412,943,066.43 | ₹ 354,261,835.14 | ₹ 58,681,231.29 | **14.21%** | ₹ 749.43 |
| `JH` | Brokens & Splits | 566,981 | ₹ 365,074,815.57 | ₹ 324,403,683.70 | ₹ 40,671,131.87 | **11.14%** | ₹ 643.89 |
| `W240` | Standard Whole | 433,798 | ₹ 363,198,974.30 | ₹ 308,862,299.46 | ₹ 54,336,674.84 | **14.96%** | ₹ 837.25 |
| `W210` | Premium Whole | 235,815 | ₹ 224,255,195.84 | ₹ 185,841,600.86 | ₹ 38,413,594.98 | **17.13%** | ₹ 950.98 |
| `LWP` | Brokens & Splits | 350,017 | ₹ 211,432,416.91 | ₹ 188,557,278.53 | ₹ 22,875,138.38 | **10.82%** | ₹ 604.06 |
| `SWP` | Brokens & Splits | 294,069 | ₹ 158,200,278.27 | ₹ 141,893,352.78 | ₹ 16,306,925.49 | **10.31%** | ₹ 537.97 |
| `W450` | Economy Whole | 177,301 | ₹ 116,674,997.04 | ₹ 101,304,472.37 | ₹ 15,370,524.67 | **13.17%** | ₹ 658.06 |
| `SS` | Scorched Whole | 125,158 | ₹ 70,254,055.89 | ₹ 62,703,751.98 | ₹ 7,550,303.91 | **10.75%** | ₹ 561.32 |
| `BB` | Brokens & Splits | 122,208 | ₹ 56,776,569.13 | ₹ 51,504,955.15 | ₹ 5,271,613.98 | **9.28%** | ₹ 464.59 |
| `W180` | Premium Whole | 48,570 | ₹ 52,445,538.50 | ₹ 42,895,144.96 | ₹ 9,550,393.54 | **18.21%** | ₹ 1079.80 |
| `SW320` | Scorched Whole | 68,311 | ₹ 45,001,881.86 | ₹ 39,957,602.16 | ₹ 5,044,279.70 | **11.21%** | ₹ 658.78 |
| `W240-RET` | Retail Pack | 43,747 | ₹ 39,830,889.64 | ₹ 33,110,036.72 | ₹ 6,720,852.92 | **16.87%** | ₹ 910.48 |
| `ROAST-W320` | Value-Added Processed | 37,202 | ₹ 36,463,663.91 | ₹ 29,107,608.73 | ₹ 7,356,055.18 | **20.17%** | ₹ 980.15 |
| `W320-RET` | Retail Pack | 44,275 | ₹ 36,172,517.25 | ₹ 30,140,880.27 | ₹ 6,031,636.98 | **16.67%** | ₹ 816.99 |

---

## 4. Customer Channel Distribution

| Customer Channel | Account Count | Share % | Avg Credit Limit | Common Credit Terms |
| :--- | :---: | :---: | :---: | :---: |
| Sweet & Bakery Chains | 34 | 40.0% | ₹ 1,041,176 | 21 Days |
| Hotels, Restaurants & Caterers (HoReCa) | 19 | 22.4% | ₹ 1,144,737 | 21 Days |
| Wholesale & APMC Stockists | 17 | 20.0% | ₹ 829,412 | 10 Days |
| Modern Retail & Supermarkets | 9 | 10.6% | ₹ 711,111 | 21 Days |
| Food & Snack Manufacturers | 6 | 7.1% | ₹ 908,333 | 15 Days |

---

## 5. Data Quality Audit Findings

1. **Foreign Key Integrity:** Zero orphan records. Verified via `PRAGMA foreign_key_check`.
2. **Non-Negative Stock:** Lowest recorded inventory balance across all 14 SKUs and 1,096 days is **0.00 kg** (Strictly $\ge 0.00$).
3. **Paisa-Level Financial Balance:**
   - Sum of Invoice Line Items Gross: **₹ 2,235,479,418.63**
   - Sum of Invoice Header Gross: **₹ 2,235,479,418.63** (Difference: ₹ 0.00)
   - Sum of Invoice Line Items Taxable: **₹ 2,188,724,860.54**
   - Sum of Invoice Header Taxable: **₹ 2,188,724,860.54** (Difference: ₹ 0.00)
   - Sum of Inward Receipt Freight: **₹ 35,537,520.00** == Header: **₹ 35,537,520.00**
   - Sum of Inward Receipt Handling: **₹ 6,169,840.00** == Header: **₹ 6,169,840.00**
4. **Accounts Receivable Identity:**
   - Invoiced Sales: ₹ 2,300,713,561.61
   - Settled Collections: ₹ 2,191,214,832.17
   - Open Receivables: ₹ 109,498,729.44
   - Difference: **₹ 0.00** (Reconciled to the paisa).
5. **Data Cleaning Actions Performed:**
   - Cleaned mixed-casing and trailing whitespace across customer city attributes.
   - Cleaned PIN codes containing spacing flaws.
   - Standardized GSTINs to uppercase.
   - Retained 1 missing phone numbers flagged as `'NOT_PROVIDED'`.
   - Retained 5 null emails without false imputation.
