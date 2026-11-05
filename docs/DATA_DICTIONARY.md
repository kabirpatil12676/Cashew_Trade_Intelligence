# DATA DICTIONARY: Cashew Trade Intelligence
## Wholesale Business Analytics & Decision Support System
**Enterprise Relational & Dimensional Data Schema**

---

> [!NOTE]
> This data dictionary defines the unified operational relational schema (OLTP database in SQLite) and the conformed dimensional model (Star Schema for Power BI and analytical SQL views). All monetary values are denominated in **Indian Rupees (INR)** and weights in **Kilograms (kg)**.

---

## 1. Product Master (`products` / `dim_product`)

- **Business Purpose:** Central catalog of all cashew kernel grades, packaging configurations, standard costs, and target pricing.
- **Table Grain:** One record per unique Stock Keeping Unit (SKU).
- **Primary Key:** `sku_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `sku_id` | `VARCHAR(20)` | `string` | Text | No | PK | Unique identifier for product SKU. Format: `SKU-[GRADE]-[TYPE]`. | `SKU-W320-BULK` |
| `sku_code` | `VARCHAR(15)` | `string` | Text | No | UK | Short commercial trade code. | `W320-10K` |
| `product_name` | `VARCHAR(100)` | `string` | Text | No | - | Full commercial product description. | `W320 White Whole Cashew Kernels 10kg Tin` |
| `grade_code` | `VARCHAR(15)` | `string` | Text | No | - | Standard CEPCI grade identifier (`W180`, `W210`, `W240`, `W320`, `W450`, `SW320`, `SS`, `JH`, `LWP`, `SWP`, `BB`, `W320-RET`, `W240-RET`, `ROAST-W320`). | `W320` |
| `grade_category` | `VARCHAR(30)` | `string` | Text | No | - | Commercial category: `Premium Whole`, `Standard Whole`, `Economy Whole`, `Scorched Whole`, `Brokens & Splits`, `Value-Added Processed`. | `Standard Whole` |
| `kernel_type` | `VARCHAR(20)` | `string` | Text | No | - | Physical structure: `Whole`, `Brokens`, `Processed`. | `Whole` |
| `count_per_pound_min` | `INTEGER` | `Int64` | Whole Number | Yes | $\ge 0$ | Min kernel count per pound (453.59g). Null for brokens/splits. | `300` |
| `count_per_pound_max` | `INTEGER` | `Int64` | Whole Number | Yes | $\ge \text{min}$ | Max kernel count per pound. Null for brokens/splits. | `320` |
| `packaging_type` | `VARCHAR(30)` | `string` | Text | No | - | Commercial packaging: `10kg Vacuum Tin`, `20kg Vacuum Carton`, `10kg Carton (500g x 20)`. | `10kg Vacuum Tin` |
| `unit_weight_kg` | `DECIMAL(6,2)` | `float64` | Decimal | No | $> 0$ | Net weight of primary commercial packaging unit in kilograms. | `10.00` |
| `standard_cost_inr` | `DECIMAL(10,2)` | `float64` | Decimal | No | $> 0$ | Scenario benchmark procurement cost per kg (ex-mill). Used for PPV analysis. | `620.00` |
| `base_list_price_inr`| `DECIMAL(10,2)` | `float64` | Decimal | No | $> \text{cost}$ | Scenario catalog selling price per kg (ex-warehouse, before discount and GST). | `720.00` |
| `target_margin_pct` | `DECIMAL(5,2)` | `float64` | Percentage | No | $0 - 100$ | Catalog gross margin percentage: $(\text{list} - \text{standard\_cost}) / \text{list} \times 100$. | `13.89` |
| `gst_rate_pct` | `DECIMAL(4,2)` | `float64` | Percentage | No | `5.00` or `12.00`| Scenario GST rate. Plain kernels = 5%, Roasted/Processed = 12%. | `5.00` |
| `hsn_code` | `VARCHAR(10)` | `string` | Text | No | - | HSN Code: `080132` (plain kernels), `210690` (roasted). | `080132` |
| `reorder_level_kg` | `DECIMAL(10,2)` | `float64` | Decimal | No | $> 0$ | Inventory threshold triggering replenishment PO. | `1500.00` |
| `safety_stock_kg` | `DECIMAL(10,2)` | `float64` | Decimal | No | $> 0$ | Buffer stock threshold. | `750.00` |
| `is_active` | `BOOLEAN` | `boolean` | True/False | No | - | Active listing status. | `TRUE` |

---

## 2. Customer Master (`customers` / `dim_customer`)

- **Business Purpose:** Wholesale buyers, credit profiles, and commercial classifications.
- **Table Grain:** One record per customer trade account.
- **Primary Key:** `customer_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `customer_id` | `VARCHAR(15)` | `string` | Text | No | PK | Unique customer account code. Format: `CUST-[0-9]{4}`. | `CUST-1042` |
| `customer_name` | `VARCHAR(120)` | `string` | Text | No | - | Registered legal entity name. | `Chitale Sweets & Confectioners LLP` |
| `trade_name` | `VARCHAR(120)` | `string` | Text | No | - | Commercial storefront or display trade name. | `Chitale Bandhu Mithaiwale` |
| `customer_channel` | `VARCHAR(40)` | `string` | Text | No | - | Unified channel taxonomy: `Sweet & Bakery Chains`, `Wholesale & APMC Stockists`, `Hotels, Restaurants & Caterers (HoReCa)`, `Food & Snack Manufacturers`, `Modern Retail & Supermarkets`. | `Sweet & Bakery Chains` |
| `customer_tier` | `VARCHAR(10)` | `string` | Text | No | - | Standard tier classification: `Tier 1`, `Tier 2`, `Tier 3`. | `Tier 1` |
| `contact_person` | `VARCHAR(80)` | `string` | Text | Yes | - | Lead buyer name *(raw stage contains trailing whitespace)*. | `Sunil Chitale` |
| `phone_number` | `VARCHAR(20)` | `string` | Text | Yes | - | Business phone *(raw stage contains ~4% null)*. | `+91 98220 12345` |
| `email` | `VARCHAR(100)` | `string` | Text | Yes | - | Invoicing email *(raw stage contains ~4% null; left null, not falsely imputed)*. | `orders@chitalesweets.com` |
| `city` | `VARCHAR(50)` | `string` | Text | No | - | Operating city *(raw stage contains mixed casing)*. | `Pune` |
| `state` | `VARCHAR(40)` | `string` | Text | No | - | Indian state: `Maharashtra`, `Goa`, `Karnataka`. | `Maharashtra` |
| `state_code` | `VARCHAR(2)` | `string` | Text | No | - | Indian GST State Code (`27` for Maharashtra, `30` for Goa, `29` for Karnataka). | `27` |
| `pincode` | `VARCHAR(10)` | `string` | Text | No | - | Postal PIN code. | `411030` |
| `gstin` | `VARCHAR(15)` | `string` | Text | Yes | UK | 15-digit GSTIN. | `27AAAFC1234F1Z8` |
| `credit_limit_inr` | `DECIMAL(12,2)` | `float64` | Decimal | No | $\ge 0$ | Maximum approved credit limit in INR. | `1500000.00` |
| `credit_terms_days` | `INTEGER` | `Int64` | Whole Number | No | $\ge 0$ | Agreed payment tenure in days (`0` for COD, `15`, `30`, `45`). | `30` |
| `is_active` | `BOOLEAN` | `boolean` | True/False | No | - | Active commercial status. | `TRUE` |

---

## 3. Supplier Master (`suppliers` / `dim_supplier`)

- **Business Purpose:** Cashew kernel primary mills, import processors, and aggregators.
- **Table Grain:** One record per supplier business.
- **Primary Key:** `supplier_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `supplier_id` | `VARCHAR(15)` | `string` | Text | No | PK | Unique supplier code. Format: `SUPP-[0-9]{3}`. | `SUPP-007` |
| `supplier_name` | `VARCHAR(120)` | `string` | Text | No | - | Registered business name of the processing unit. | `Sawantwadi Cashew Processors Pvt Ltd` |
| `supplier_type` | `VARCHAR(40)` | `string` | Text | No | - | Category: `Primary RCN Processor & Miller`, `Port Importer & Processor`, `Regional Processing Mill`, `Wholesale Aggregator & Broker`. | `Primary RCN Processor & Miller` |
| `contact_person` | `VARCHAR(80)` | `string` | Text | Yes | - | Sales manager or mill manager name. | `Ramesh Sawant` |
| `phone_number` | `VARCHAR(20)` | `string` | Text | Yes | - | Business phone number. | `+91 94224 88776` |
| `email` | `VARCHAR(100)` | `string` | Text | Yes | - | Billing email address. | `orders@sawantwadicashews.com` |
| `city` | `VARCHAR(50)` | `string` | Text | No | - | Sourcing city / mill location. | `Sawantwadi` |
| `state` | `VARCHAR(40)` | `string` | Text | No | - | State name. | `Maharashtra` |
| `state_code` | `VARCHAR(2)` | `string` | Text | No | - | GST state code. | `27` |
| `gstin` | `VARCHAR(15)` | `string` | Text | No | UK | 15-digit GSTIN. | `27AABCS9876G1Z2` |
| `lead_time_days` | `INTEGER` | `Int64` | Whole Number | No | $> 0$ | Average procurement lead time in days. | `4` |
| `payment_terms_days`| `INTEGER` | `Int64` | Whole Number | No | $\ge 0$ | Agreed credit terms from supplier in days. | `15` |
| `quality_rating` | `DECIMAL(3,2)` | `float64` | Decimal | No | $1.0 - 5.0$ | Supplier performance score. | `4.65` |
| `is_active` | `BOOLEAN` | `boolean` | True/False | No | - | Active approved vendor status. | `TRUE` |

---

## 4. Geography Master (`dim_geography`)

- **Business Purpose:** Standardized geographic hierarchy and freight routing tiers.
- **Table Grain:** One record per unique trade city.
- **Primary Key:** `city_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `city_id` | `VARCHAR(10)` | `string` | Text | No | PK | Standardized geography ID. Format: `GEO-[0-9]{3}`. | `GEO-004` |
| `city_name` | `VARCHAR(50)` | `string` | Text | No | UK | Standardized clean city name. | `Kolhapur` |
| `district` | `VARCHAR(50)` | `string` | Text | No | - | Administrative district. | `Kolhapur` |
| `state` | `VARCHAR(40)` | `string` | Text | No | - | State name. | `Maharashtra` |
| `state_code` | `VARCHAR(2)` | `string` | Text | No | - | GST State code (`27`, `30`, `29`). | `27` |
| `region` | `VARCHAR(30)` | `string` | Text | No | - | Commercial trade region. | `Western Maharashtra` |
| `distance_from_hub_km`| `INTEGER`| `Int64` | Whole Number | No | $\ge 0$ | One-way transit distance in km from central warehouse in Kolhapur. | `0` |
| `logistics_tier` | `VARCHAR(20)` | `string` | Text | No | - | Freight routing tier: `Local Hub (0-50km)`, `Regional Near (51-200km)`, `Long Haul (>200km)`. | `Local Hub (0-50km)` |

---

## 5. Enterprise Date Dimension (`dim_date`)

- **Business Purpose:** Master calendar table enabling date filtering, seasonality analysis, and time-intelligence DAX functions.
- **Table Grain:** One record per calendar day (2023-01-01 to 2025-12-31, 1,096 records).
- **Primary Key:** `date_key` (Format: `YYYYMMDD`)

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `date_key` | `INTEGER` | `Int64` | Whole Number | No | PK | Numeric date key in `YYYYMMDD` format. | `20241018` |
| `calendar_date` | `DATE` | `datetime64[ns]` | Date | No | UK | Full calendar date (`YYYY-MM-DD`). | `2024-10-18` |
| `year` | `INTEGER` | `Int64` | Whole Number | No | - | Calendar year (`2023`, `2024`, `2025`). | `2024` |
| `quarter_name` | `VARCHAR(6)` | `string` | Text | No | - | Calendar quarter: `Q1`, `Q2`, `Q3`, `Q4`. | `Q4` |
| `year_quarter` | `VARCHAR(8)` | `string` | Text | No | - | Year and quarter string (`2024-Q4`). | `2024-Q4` |
| `month_number` | `INTEGER` | `Int64` | Whole Number | No | $1 - 12$ | Calendar month number (1 to 12). | `10` |
| `month_name` | `VARCHAR(15)` | `string` | Text | No | - | Full month name (`October`). | `October` |
| `month_year` | `VARCHAR(8)` | `string` | Text | No | - | Formatted month and year (`2024-10`). | `2024-10` |
| `day_of_month` | `INTEGER` | `Int64` | Whole Number | No | $1 - 31$ | Day of month. | `18` |
| `day_of_week_number`| `INTEGER` | `Int64` | Whole Number | No | $1 - 7$ | ISO day of week (1 = Monday, 7 = Sunday). | `5` |
| `day_name` | `VARCHAR(10)` | `string` | Text | No | - | Day of week name (`Friday`). | `Friday` |
| `is_weekend` | `BOOLEAN` | `boolean` | True/False | No | - | Saturday or Sunday flag. | `FALSE` |
| `fiscal_year` | `VARCHAR(8)` | `string` | Text | No | - | Indian Fiscal Year (`FY2023-24`, `FY2024-25`, `FY2025-26`). | `FY2024-25` |
| `fiscal_quarter` | `VARCHAR(6)` | `string` | Text | No | - | Fiscal quarter: `FQ1` (Apr-Jun), `FQ2` (Jul-Sep), `FQ3` (Oct-Dec), `FQ4` (Jan-Mar). | `FQ3` |
| `fiscal_month_number`| `INTEGER`| `Int64` | Whole Number | No | $1 - 12$ | Fiscal month index (1 = April, 12 = March). | `7` |
| `trading_season` | `VARCHAR(30)` | `string` | Text | No | - | Cashew season: `Harvest & Procurement (Mar-Jun)`, `Monsoon Lean (Jul)`, `Festive Peak (Aug-Nov)`, `Winter & Wedding (Dec-Feb)`. | `Festive Peak (Aug-Nov)` |
| `is_festive_peak` | `BOOLEAN` | `boolean` | True/False | No | - | Peak festive commercial buying window flag. | `TRUE` |

---

## 6. Procurement Inward Consignments (`purchase_receipts` & `purchase_receipt_items`)

### 6.1 Purchase Receipts Header (`purchase_receipts`)
- **Table Grain:** One record per inward consignment shipment.
- **Primary Key:** `receipt_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `receipt_id` | `VARCHAR(20)` | `string` | Text | No | PK | Goods Receipt Note identifier. Format: `GRN-[0-9]{6}`. | `GRN-001248` |
| `po_number` | `VARCHAR(20)` | `string` | Text | No | - | Associated Purchase Order number. Format: `PO-[0-9]{6}`. | `PO-001192` |
| `supplier_id` | `VARCHAR(15)` | `string` | Text | No | FK | Reference to `suppliers`. | `SUPP-007` |
| `order_date` | `DATE` | `datetime64[ns]` | Date | No | - | Date PO was placed. | `2024-04-10` |
| `receipt_date` | `DATE` | `datetime64[ns]` | Date | No | $\ge \text{order\_date}$ | Warehouse physical receipt date. | `2024-04-14` |
| `supplier_invoice_no`| `VARCHAR(30)`| `string` | Text | No | - | External supplier billing invoice reference. | `INV/24-25/089` |
| `total_quantity_kg`| `DECIMAL(10,2)` | `float64` | Decimal | No | $> 0$ | Total consignment weight in kg: $\sum \text{quantity\_kg}$. | `4000.00` |
| `subtotal_amount` | `DECIMAL(12,2)` | `float64` | Decimal | No | $> 0$ | Total base purchase value: $\sum \text{base\_amount}$. | `2480000.00` |
| `freight_charges` | `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | Inward transport logistics invoice amount in INR. | `48000.00` |
| `handling_charges`| `DECIMAL(8,2)` | `float64` | Decimal | No | $\ge 0$ | Hamali and warehouse unloading labor charges in INR. | `8000.00` |
| `gst_amount` | `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | Inward GST on base purchase amount (eligible for ITC). | `124000.00` |
| `total_receipt_amount`| `DECIMAL(12,2)`| `float64` | Decimal | No | - | Total consignment cost: $\text{subtotal} + \text{freight} + \text{handling} + \text{gst}$. | `2660000.00` |
| `payment_status` | `VARCHAR(20)` | `string` | Text | No | - | Supplier payment settlement state: `Paid`, `Pending`. | `Paid` |

### 6.2 Purchase Receipt Items (`purchase_receipt_items` / `fact_purchase_item`)
- **Table Grain:** One record per SKU received within a purchase consignment.
- **Primary Key:** `receipt_item_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `receipt_item_id` | `VARCHAR(25)` | `string` | Text | No | PK | Unique line identifier. Format: `GRNI-[0-9]{8}`. | `GRNI-00003412` |
| `receipt_id` | `VARCHAR(20)` | `string` | Text | No | FK | Header reference to `purchase_receipts`. | `GRN-001248` |
| `sku_id` | `VARCHAR(20)` | `string` | Text | No | FK | Reference to `products`. | `SKU-W320-BULK` |
| `quantity_kg` | `DECIMAL(10,2)` | `float64` | Decimal | No | $> 0$ | Inward quantity received in kilograms. | `2000.00` |
| `base_unit_price` | `DECIMAL(10,2)` | `float64` | Decimal | No | $> 0$ | Base purchase price per kg in INR. | `620.00` |
| `base_amount` | `DECIMAL(12,2)` | `float64` | Decimal | No | - | Line base cost: $\text{quantity\_kg} \times \text{base\_unit\_price}$. | `1240000.00` |
| `allocated_freight`| `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | Freight apportioned on weight basis with residual plug on final line. | `24000.00` |
| `allocated_handling`| `DECIMAL(8,2)`| `float64` | Decimal | No | $\ge 0$ | Handling apportioned on weight basis with residual plug on final line. | `4000.00` |
| `landed_cost_amount`| `DECIMAL(12,2)`| `float64` | Decimal | No | - | Total capitalized cost: $\text{base\_amount} + \text{freight} + \text{handling}$. | `1268000.00` |
| `landed_unit_cost`| `DECIMAL(10,4)` | `float64` | Decimal | No | - | True capitalized cost per kg: $\text{landed\_cost\_amount} / \text{quantity\_kg}$. | `634.0000` |
| `gst_rate_pct` | `DECIMAL(4,2)` | `float64` | Percentage | No | - | Scenario GST rate (5.00% or 12.00%). | `5.00` |
| `gst_amount` | `DECIMAL(10,2)` | `float64` | Decimal | No | - | Line GST: $\text{round}(\text{base\_amount} \times (\text{gst\_rate} / 100), 2)$. | `62000.00` |

---

## 7. Sales Invoices & Line Items (`sales_invoices` & `sales_invoice_items` / `fact_sales_item`)

### 7.1 Sales Invoices Header (`sales_invoices`)
- **Table Grain:** One record per sales invoice issued.
- **Primary Key:** `invoice_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `invoice_id` | `VARCHAR(20)` | `string` | Text | No | PK | Internal unique surrogate invoice identifier. Format: `SINV-[0-9]{7}`. | `SINV-0002845` |
| `invoice_number` | `VARCHAR(25)` | `string` | Text | No | UK | Commercial sequential tax invoice number. Format: `KKT/YY-YY/XXXX`. | `KKT/24-25/1402` |
| `customer_id` | `VARCHAR(15)` | `string` | Text | No | FK | Reference to `customers`. | `CUST-1042` |
| `invoice_date` | `DATE` | `datetime64[ns]` | Date | No | FK to DimDate | Commercial billing and tax point date. | `2024-10-18` |
| `due_date` | `DATE` | `datetime64[ns]` | Date | No | $\ge \text{invoice\_date}$ | Payment maturity date based on credit terms. | `2024-11-17` |
| `payment_terms_days`| `INTEGER` | `Int64` | Whole Number | No | - | Agreed credit window (`0`, `15`, `30`, `45` days). | `30` |
| `total_quantity_kg`| `DECIMAL(10,2)` | `float64` | Decimal | No | $> 0$ | Total order weight in kg: $\sum \text{quantity\_kg}$. | `850.00` |
| `gross_subtotal` | `DECIMAL(12,2)` | `float64` | Decimal | No | $> 0$ | Gross catalog value before discounts: $\sum \text{gross\_amount}$. | `612000.00` |
| `discount_amount` | `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | Total trade discount deducted: $\sum \text{discount\_amount}$. | `18360.00` |
| `net_taxable_amount`| `DECIMAL(12,2)`| `float64` | Decimal | No | - | **Core Net Sales Revenue** (ex-GST): $\text{gross\_subtotal} - \text{discount\_amount}$. | `593640.00` |
| `cgst_amount` | `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | Central GST (Maharashtra intra-state). Zero for inter-state. | `14841.00` |
| `sgst_amount` | `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | State GST (Maharashtra intra-state). Zero for inter-state. | `14841.00` |
| `igst_amount` | `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | Integrated GST (Goa/Karnataka inter-state). Zero for intra-state. | `0.00` |
| `total_gst_amount`| `DECIMAL(10,2)` | `float64` | Decimal | No | - | Total statutory tax: $\text{cgst} + \text{sgst} + \text{igst}$. | `29682.00` |
| `total_invoice_amount`|`DECIMAL(12,2)`| `float64` | Decimal | No | - | Final commercial invoice value payable by customer: $\text{net\_taxable} + \text{total\_gst}$. | `623322.00` |

### 7.2 Sales Invoice Items (`sales_invoice_items` / `fact_sales_item`)
- **Table Grain:** One record per SKU billed on a sales invoice.
- **Primary Key:** `invoice_item_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `invoice_item_id` | `VARCHAR(25)` | `string` | Text | No | PK | Unique line identifier. Format: `SINVI-[0-9]{8}`. | `SINVI-00007812` |
| `invoice_id` | `VARCHAR(20)` | `string` | Text | No | FK | Reference to `sales_invoices`. | `SINV-0002845` |
| `sku_id` | `VARCHAR(20)` | `string` | Text | No | FK | Reference to `products`. | `SKU-W320-BULK` |
| `quantity_kg` | `DECIMAL(10,2)` | `float64` | Decimal | No | $> 0$ | Dispatched weight in kilograms. | `500.00` |
| `unit_list_price` | `DECIMAL(10,2)` | `float64` | Decimal | No | $> 0$ | Catalog list price per kg at transaction date. | `720.00` |
| `gross_amount` | `DECIMAL(12,2)` | `float64` | Decimal | No | - | Gross catalog value: $\text{quantity\_kg} \times \text{unit\_list\_price}$. | `360000.00` |
| `discount_pct` | `DECIMAL(4,2)` | `float64` | Percentage | No | $0.00 - 7.00$ | Contracted trade discount percentage (strictly capped at 7.00%). | `3.00` |
| `discount_amount` | `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | Line discount: $\text{round}(\text{gross\_amount} \times (\text{discount\_pct} / 100), 2)$. | `10800.00` |
| `net_taxable_amount`| `DECIMAL(12,2)`| `float64` | Decimal | No | - | Line Net Revenue: $\text{gross\_amount} - \text{discount\_amount}$. | `349200.00` |
| `unit_cost_mac` | `DECIMAL(10,4)` | `float64` | Decimal | No | $> 0$ | Prevailing Moving Average Cost per kg at exact time of order dispatch. | `618.5000` |
| `total_cogs_amount`| `DECIMAL(12,2)` | `float64` | Decimal | No | - | Cost of Goods Sold: $\text{round}(\text{quantity\_kg} \times \text{unit\_cost\_mac}, 2)$. | `309250.00` |
| `line_gross_profit`| `DECIMAL(12,2)` | `float64` | Decimal | No | - | Trading gross profit: $\text{net\_taxable\_amount} - \text{total\_cogs\_amount}$. | `39950.00` |
| `gst_rate_pct` | `DECIMAL(4,2)` | `float64` | Percentage | No | - | Statutory GST rate applied (`5.00` or `12.00`). | `5.00` |
| `gst_amount` | `DECIMAL(10,2)` | `float64` | Decimal | No | - | Line GST: $\text{round}(\text{net\_taxable\_amount} \times (\text{gst\_rate\_pct} / 100), 2)$. | `17460.00` |

---

## 8. Customer Cash Collections & Allocations (`customer_payments` & `payment_allocations`)

### 8.1 Customer Payments Header (`customer_payments`)
- **Table Grain:** One record per remittance received.
- **Primary Key:** `payment_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `payment_id` | `VARCHAR(20)` | `string` | Text | No | PK | Remittance voucher ID. Format: `PMT-[0-9]{7}`. | `PMT-0003419` |
| `customer_id` | `VARCHAR(15)` | `string` | Text | No | FK | Reference to `customers`. | `CUST-1042` |
| `payment_date` | `DATE` | `datetime64[ns]` | Date | No | FK to DimDate | Bank credit date. | `2024-11-15` |
| `payment_amount` | `DECIMAL(12,2)` | `float64` | Decimal | No | $> 0$ | Total funds received in INR. | `623322.00` |
| `payment_mode` | `VARCHAR(20)` | `string` | Text | No | - | Remittance channel: `RTGS`, `NEFT`, `Cheque / Clearing`, `UPI / Spot`. | `RTGS` |
| `reference_number`| `VARCHAR(40)` | `string` | Text | No | - | Bank UTR or confirmation reference. | `HDFCR5202411158912` |
| `unallocated_amount`|`DECIMAL(10,2)`| `float64` | Decimal | No | $\ge 0$ | Residual unapplied cash balance: $\text{payment\_amount} - \sum \text{allocated}$. | `0.00` |

### 8.2 Payment Allocations (`payment_allocations`)
- **Table Grain:** One record per invoice settled (in whole or part) by a payment.
- **Primary Key:** `allocation_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `allocation_id` | `VARCHAR(25)` | `string` | Text | No | PK | Allocation ID. Format: `ALOC-[0-9]{8}`. | `ALOC-00004812` |
| `payment_id` | `VARCHAR(20)` | `string` | Text | No | FK | Reference to `customer_payments`. | `PMT-0003419` |
| `invoice_id` | `VARCHAR(20)` | `string` | Text | No | FK | Reference to settled `sales_invoices`. | `SINV-0002845` |
| `customer_id` | `VARCHAR(15)` | `string` | Text | No | FK | Customer key (must match both payment and invoice). | `CUST-1042` |
| `allocation_date` | `DATE` | `datetime64[ns]` | Date | No | $\ge \text{invoice\_date}$ | Settlement date. | `2024-11-15` |
| `allocated_amount`| `DECIMAL(12,2)` | `float64` | Decimal | No | $> 0$ | Currency value allocated to settle invoice balance. | `623322.00` |

---

## 9. Inventory Movement Ledger & Valuation (`inventory_ledger`)

- **Table Grain:** One record per inventory transaction event per SKU.
- **Primary Key:** `entry_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `entry_id` | `VARCHAR(25)` | `string` | Text | No | PK | Sequential stock transaction ID. Format: `LEDG-[0-9]{9}`. | `LEDG-000015940` |
| `sequence_no` | `INTEGER` | `Int64` | Whole Number | No | UK | Deterministic event sequence counter ($1, 2, 3, \dots$). | `15940` |
| `transaction_timestamp`|`DATETIME`| `datetime64[ns]`| Date/Time | No | - | Exact transaction timestamp. | `2024-10-18 14:30:00` |
| `transaction_type`| `VARCHAR(25)` | `string` | Text | No | - | Event type: `OPENING_BALANCE`, `INWARD_RECEIPT`, `OUTWARD_SALE`, `ADJUSTMENT_SHRINKAGE`. | `OUTWARD_SALE` |
| `reference_type` | `VARCHAR(20)` | `string` | Text | No | - | Document type: `SETUP`, `PURCHASE_RECEIPT`, `SALES_INVOICE`, `ADJUSTMENT`. | `SALES_INVOICE` |
| `reference_id` | `VARCHAR(25)` | `string` | Text | No | - | Header reference (`SETUP-2023`, `GRN-xxxxxx`, `SINV-xxxxxx`). | `SINV-0002845` |
| `reference_item_id`|`VARCHAR(25)`| `string` | Text | Yes | - | Line reference (`GRNI-xxxxxx`, `SINVI-xxxxxx`). | `SINVI-00007812` |
| `sku_id` | `VARCHAR(20)` | `string` | Text | No | FK | Reference to `products`. | `SKU-W320-BULK` |
| `quantity_in_kg` | `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | Physical quantity received. | `0.00` |
| `quantity_out_kg` | `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | Physical quantity dispatched. | `500.00` |
| `balance_qty_kg` | `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | On-hand balance post-transaction (guaranteed non-negative). | `3450.00` |
| `transaction_unit_cost`|`DECIMAL(10,4)`| `float64` | Decimal | No | $\ge 0$ | Landed cost for inward; prevailing MAC for outward and shrinkage. | `618.5000` |
| `inventory_value` | `DECIMAL(14,2)` | `float64` | Decimal | No | $\ge 0$ | Total stock asset value post-transaction in INR. | `2133825.00` |
| `moving_avg_cost` | `DECIMAL(10,4)` | `float64` | Decimal | No | $> 0$ | Recalculated Moving Average Cost per kg post-transaction. | `618.5000` |

---

## 10. Physical Inventory Layers & Ageing (`inventory_layers`)

- **Table Grain:** One record per receipt consignment batch per SKU.
- **Primary Key:** `layer_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `layer_id` | `VARCHAR(25)` | `string` | Text | No | PK | Batch layer ID. Format: `LAY-[0-9]{8}`. | `LAY-00001248` |
| `receipt_id` | `VARCHAR(20)` | `string` | Text | No | FK | Reference to `purchase_receipts` or `SETUP`. | `GRN-001248` |
| `receipt_date` | `DATE` | `datetime64[ns]` | Date | No | - | Inward arrival date. | `2024-04-14` |
| `supplier_id` | `VARCHAR(15)` | `string` | Text | No | FK | Supplier who provided the batch. | `SUPP-007` |
| `sku_id` | `VARCHAR(20)` | `string` | Text | No | FK | Reference to `products`. | `SKU-W320-BULK` |
| `initial_qty_kg` | `DECIMAL(10,2)` | `float64` | Decimal | No | $> 0$ | Inward batch weight received. | `2000.00` |
| `remaining_qty_kg`| `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | Unsold physical balance in this receipt layer (depleted FIFO). | `450.00` |
| `landed_unit_cost`| `DECIMAL(10,4)` | `float64` | Decimal | No | $> 0$ | Batch landed purchase cost per kg. | `634.0000` |
| `is_depleted` | `BOOLEAN` | `boolean` | True/False | No | - | Flag indicating $\text{remaining\_qty\_kg} == 0$. | `FALSE` |

---

## 11. Unfulfilled Customer Demand (`unfulfilled_orders`)

- **Table Grain:** One record per customer order request line that could not be fully met due to zero or partial stock.
- **Primary Key:** `unmet_id`

| Column Name | SQL Type | Pandas Type | Power BI Type | Nullable | Key / Constraint | Description & Business Rules | Example Value |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `unmet_id` | `VARCHAR(25)` | `string` | Text | No | PK | Unfulfilled request record ID. Format: `UNMET-[0-9]{7}`. | `UNMET-0000412` |
| `order_date` | `DATE` | `datetime64[ns]` | Date | No | FK to DimDate | Date customer requested order. | `2024-10-18` |
| `customer_id` | `VARCHAR(15)` | `string` | Text | No | FK | Customer account who placed request. | `CUST-1015` |
| `sku_id` | `VARCHAR(20)` | `string` | Text | No | FK | SKU requested. | `SKU-W180-BULK` |
| `requested_qty_kg`| `DECIMAL(10,2)` | `float64` | Decimal | No | $> 0$ | Quantity requested by customer. | `400.00` |
| `fulfilled_qty_kg`| `DECIMAL(10,2)` | `float64` | Decimal | No | $\ge 0$ | Quantity actually dispatched and invoiced. | `150.00` |
| `unmet_qty_kg` | `DECIMAL(10,2)` | `float64` | Decimal | No | $> 0$ | Lost / unfulfilled demand: $\text{requested} - \text{fulfilled}$. | `250.00` |
| `reason_code` | `VARCHAR(30)` | `string` | Text | No | - | Fulfillment failure reason: `STOCKOUT_ZERO_STOCK`, `STOCKOUT_PARTIAL_FILL`. | `STOCKOUT_PARTIAL_FILL` |
