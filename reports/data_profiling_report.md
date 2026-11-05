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
| **Top-Line Revenue** | Net Sales Revenue (ex-GST) | **₹ 647,213,951.94** | Target: ₹ 180M – ₹ 220M (On Target) |
| **Sales Tonnage** | Total Physical Sales Volume | **915.69 MT** (915,694 kg) | Target: 260 – 310 MT / yr |
| **Average Selling Price** | Blended Realized ASP | **₹ 706.80 / kg** | Target: ₹ 680 – ₹ 730 / kg |
| **Average Order Value** | Average Order Size (AOV) | **₹ 209,115.98** | Target: ₹ 175k – ₹ 240k |
| **Gross Profit** | Trading Gross Profit | **₹ 82,712,283.34** | Target: ₹ 23M – ₹ 29M / yr |
| **Gross Margin %** | Blended Realized Gross Margin | **12.78%** | Target Band: **12.50% – 14.50%** (Calibrated) |
| **Procurement Spend** | Total Landed Procurement | **₹ 580,445,737.20** | Across 294 consignments |
| **Logistics Burden** | Inward Freight & Handling Burden | **2.24%** | Target: 1.80% – 2.50% |
| **Accounts Receivable** | Gross Invoiced Amount (with GST) | **₹ 680,176,504.27** | Statutory GST included |
| **Cash Collections** | Settled Cash Remittances | **₹ 658,907,504.94** | Collection Rate: **96.87%** |
| **Outstanding Debt** | Current Accounts Receivable | **₹ 21,268,999.33** | Validated to the paisa |
| **Order Fill Rate** | Demand Fulfillment Rate | **99.31%** | Lost/Unmet Demand: **6.36 MT** |

---

## 2. Dataset Inventory & Schema Summary

| Table Name | Entity Description | Record Count | Column Count | Primary Key |
| :--- | :--- | :---: | :---: | :--- |
| `geography` | Regional Trade Hubs & Distance Tiers | 16 | 8 | `city_id` |
| `products` | Product SKUs & Grade Master | 14 | 18 | `sku_id` |
| `suppliers` | Cashew Mills & Import Houses | 18 | 15 | `supplier_id` |
| `customers` | Wholesale Buyers & Credit Master | 85 | 19 | `customer_id` |
| `dim_date` | Enterprise Analytical Date Calendar | 1,096 | 17 | `date_key` |
| `purchase_receipts` | Inward Consignment Headers | 294 | 13 | `receipt_id` |
| `purchase_receipt_items`| Inward Consignment Line Items | 300 | 12 | `receipt_item_id` |
| `sales_invoices` | Sales Commercial Invoices | 3,095 | 18 | `invoice_id` |
| `sales_invoice_items` | Sales Line Items & COGS | 5,886 | 14 | `invoice_item_id` |
| `customer_payments` | Bank Remittances Received | 2,937 | 7 | `payment_id` |
| `payment_allocations` | FIFO Settlement Bridge | 3,723 | 6 | `allocation_id` |
| `inventory_ledger` | Immutable Movement Ledger | 6,368 | 14 | `entry_id` |
| `inventory_layers` | FIFO Physical Batch Layers | 314 | 9 | `layer_id` |
| `unfulfilled_orders` | Unmet Customer Demand | 31 | 8 | `unmet_id` |
| `fact_inventory_daily`| Daily SKU Stock Snapshots | 15,344 | 11 | `snapshot_id` |

---

## 3. Grade-Wise Commercial Performance Breakdown

| Grade Code | Grade Category | Volume Sold (kg) | Net Revenue (INR) | Sales COGS (INR) | Gross Profit (INR) | Realized Margin % | ASP (₹/kg) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `W240` | Standard Whole | 146,262 | ₹ 122,437,575.39 | ₹ 105,208,938.60 | ₹ 17,228,636.79 | **14.07%** | ₹ 837.11 |
| `W320` | Standard Whole | 147,230 | ₹ 110,185,679.51 | ₹ 95,495,848.80 | ₹ 14,689,830.71 | **13.33%** | ₹ 748.39 |
| `JH` | Brokens & Splits | 164,457 | ₹ 105,894,112.17 | ₹ 94,533,994.89 | ₹ 11,360,117.28 | **10.73%** | ₹ 643.90 |
| `W210` | Premium Whole | 81,508 | ₹ 77,447,394.34 | ₹ 65,179,827.06 | ₹ 12,267,567.28 | **15.84%** | ₹ 950.19 |
| `SWP` | Brokens & Splits | 104,157 | ₹ 56,007,409.60 | ₹ 50,483,799.89 | ₹ 5,523,609.71 | **9.86%** | ₹ 537.72 |
| `LWP` | Brokens & Splits | 82,769 | ₹ 50,043,124.96 | ₹ 45,227,104.38 | ₹ 4,816,020.58 | **9.62%** | ₹ 604.61 |
| `W450` | Economy Whole | 69,355 | ₹ 45,628,543.34 | ₹ 39,643,106.10 | ₹ 5,985,437.24 | **13.12%** | ₹ 657.90 |
| `SS` | Scorched Whole | 32,500 | ₹ 18,282,244.49 | ₹ 16,358,699.06 | ₹ 1,923,545.43 | **10.52%** | ₹ 562.53 |
| `BB` | Brokens & Splits | 36,197 | ₹ 16,807,387.33 | ₹ 15,490,015.97 | ₹ 1,317,371.36 | **7.84%** | ₹ 464.33 |
| `W180` | Premium Whole | 9,880 | ₹ 10,659,521.40 | ₹ 8,648,584.19 | ₹ 2,010,937.21 | **18.87%** | ₹ 1078.90 |
| `SW320` | Scorched Whole | 14,700 | ₹ 9,680,726.50 | ₹ 8,503,842.41 | ₹ 1,176,884.09 | **12.16%** | ₹ 658.55 |
| `W240-RET` | Retail Pack | 9,530 | ₹ 8,688,124.17 | ₹ 7,240,249.65 | ₹ 1,447,874.52 | **16.66%** | ₹ 911.66 |
| `ROAST-W320` | Value-Added Processed | 8,770 | ₹ 8,597,901.00 | ₹ 6,769,317.73 | ₹ 1,828,583.27 | **21.27%** | ₹ 980.38 |
| `W320-RET` | Retail Pack | 8,380 | ₹ 6,854,207.74 | ₹ 5,718,339.87 | ₹ 1,135,867.87 | **16.57%** | ₹ 817.92 |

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
   - Sum of Invoice Line Items Gross: **₹ 661,167,148.30**
   - Sum of Invoice Header Gross: **₹ 661,167,148.30** (Difference: ₹ 0.00)
   - Sum of Invoice Line Items Taxable: **₹ 647,213,951.94**
   - Sum of Invoice Header Taxable: **₹ 647,213,951.94** (Difference: ₹ 0.00)
   - Sum of Inward Receipt Freight: **₹ 10,826,410.00** == Header: **₹ 10,826,410.00**
   - Sum of Inward Receipt Handling: **₹ 1,883,820.00** == Header: **₹ 1,883,820.00**
4. **Accounts Receivable Identity:**
   - Invoiced Sales: ₹ 680,176,504.27
   - Settled Collections: ₹ 658,907,504.94
   - Open Receivables: ₹ 21,268,999.33
   - Difference: **₹ 0.00** (Reconciled to the paisa).
5. **Data Cleaning Actions Performed:**
   - Cleaned mixed-casing and trailing whitespace across customer city attributes.
   - Cleaned PIN codes containing spacing flaws.
   - Standardized GSTINs to uppercase.
   - Retained 1 missing phone numbers flagged as `'NOT_PROVIDED'`.
   - Retained 5 null emails without false imputation.
