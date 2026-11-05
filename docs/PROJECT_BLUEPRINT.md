# PROJECT BLUEPRINT: Cashew Trade Intelligence
## Wholesale Business Analytics & Decision Support System
**Enterprise Commercial Analytics Solution for Konkan Kernel Traders**

---

> [!IMPORTANT]
> **Synthetic Data & Portfolio Disclosure**
> All corporate entities, customer names, vendor identities, trade records, financial values, invoices, and operational transactions documented herein are entirely synthetic. They have been deterministically modeled to reflect the realistic commercial mechanics of wholesale cashew trading in Western and Southern India for portfolio demonstration purposes. No actual commercial records, confidential pricing, or private company data were used. All benchmark costs, catalog prices, and seasonal factors are scenario parameters, not market facts.

---

## 1. Executive Summary & Portfolio Positioning

### 1.1 Business Context
**Konkan Kernel Traders** is a regional wholesale cashew kernel trading firm operating out of the Sindhudurg–Ratnagiri belt in coastal Maharashtra (famous for GI-tagged Konkan cashews), with a central distribution hub strategically located in Kolhapur to service western Maharashtra, Goa, and northern/coastal Karnataka. 

The firm acts strictly as a **kernel wholesaler and distributor** (purchasing processed kernels from primary cashew mills and port import processors, and distributing them to commercial buyers). It does **not** operate raw cashew nut (RCN) de-shelling or processing facilities.

The wholesale cashew trade in India is characterized by:
- **Severe Commodity Price Volatility:** Kernel purchasing is seasonal (March–June peak domestic crop, African import arrivals at Mangaluru/Tuticorin ports).
- **High Working Capital Lockup:** Wholesale transactions are conducted in high-value, metric-ton bulk lots on tight credit terms (15 to 45 days).
- **Grade-Driven Margin Asymmetry:** High-grade wholes (W180, W210, W240) command high gross margins and serve gift/festive retail, while broken grades (Splits, LWP, SWP, BB) move at high velocity to sweet manufacturers (kaju katli) and industrial food processors at lower margins.
- **Seasonality Risks:** Over 45% of annual retail demand occurs during the festive corridor (Raksha Bandhan in August through Diwali in November), requiring precise procurement and inventory stockpiling without suffering margin-eroding post-season stock ageing.

### 1.2 The Analytical Problem Statement
Management requires an enterprise-grade analytics platform to answer five strategic questions:
1. **Procurement Optimization:** What is our true landed purchase cost (including weight-allocated freight and handling), and how do actual purchase prices vary against our scenario baseline?
2. **Gross Margin Intelligence:** Are we pricing high-grade wholes and broken grades to achieve our blended gross margin target of 12.5–14.5%, or are trade discounts eroding margin on bulk orders?
3. **Inventory & Working Capital Health:** What is our inventory turnover by grade? Are high-value whole kernels ageing beyond 60 days in our warehouse?
4. **Credit Risk & Cash Collection:** Which customer channels (bakeries, sweet makers, modern retail, wholesale stockists) represent severe credit risk and high Days Sales Outstanding (DSO)?
5. **Demand-Supply Synchronization:** How effectively do our procurement cycles synchronize with multi-tier seasonal demand, and what volume of demand is left unfulfilled during festive peaks?

---

## 2. End-to-End System Architecture

The architecture utilizes a modular, decoupled data pipeline designed to showcase production analytics engineering best practices using Python, SQL, Excel, and Power BI.

```mermaid
flowchart TD
    subgraph S1["1. Synthetic Data Generation Engine (Python)"]
        A1["Scenario Parameters<br/>(Seasonality curves, grade pricing, discounts, lead times)"] --> A2["Deterministic Generator<br/>(Python / NumPy / Pandas, Seed: 42)"]
        A2 --> A3["Chronological State Machine<br/>(Inventory ledger, MAC valuation, FIFO layers, unmet demand)"]
        A3 --> A4["Raw Stage CSV Files<br/>(Customers, Suppliers, Products, Purchases, Sales, Payments, Allocations, Ledger, Unmet)"]
    end

    subgraph S2["2. Data Quality & Cleaning Pipeline"]
        A4 --> B1["Automated Validation Suite<br/>(Referential integrity, non-negative stock, balance reconciliation)"]
        B1 --> B2["Python Data Cleaning Engine<br/>(Standardize case, strip whitespace, validate phone/email, city aliases)"]
        B2 --> B3["Cleaned Gold CSVs"]
    end

    subgraph S3["3. Relational Database Layer"]
        B3 --> C1["SQLite Analytical Database<br/>(Strict DDL, Foreign Keys, Check Constraints, Indexed)"]
        C1 --> C2["SQL Analytical Views & Star Schema<br/>(Moving Average Cost walk-forward, AR as-of Aging, Star Facts)"]
    end

    subgraph S4["4. Independent Audit & Validation"]
        C2 --> D1["Microsoft Excel Audit Model<br/>(Independent tie-outs of MAC walk-forward, FIFO allocation, landed cost plug)"]
    end

    subgraph S5["5. Business Intelligence Layer"]
        C2 --> E1["Power BI Semantic Model<br/>(Kimball Star Schema, Conformed Dimensions, Single-direction 1:N)"]
        E1 --> E2["DAX Measure Library<br/>(Time intelligence, annualized turnover, period-matched DSI, historical DSO)"]
        E2 --> E3["Executive Decision Support Dashboards<br/>(Exec Overview, Sales & Margin, Procurement, Inventory & Age, Receivables)"]
    end
```

### 2.1 Technology Stack Rationale
- **Python (3.10+), NumPy & Pandas:** High-performance vectorized generation of transactional time series, chronological inventory state machines, and rigorous cleaning scripts.
- **SQLite (3.40+):** Local analytical relational database for fast querying, schema enforcement, and analytical view definitions.
- **SQL (ANSI Standard / SQLite dialect):** Window functions, Common Table Expressions (CTEs), analytical views, and cross-table reconciliation scripts.
- **Microsoft Excel:** Financial modeling, reconciliation audits, and independent cross-verification of moving average costs and accounts receivable.
- **Power BI Desktop:** Enterprise star-schema modeling, DAX measure formulation, and executive interactive dashboard design.

---

## 3. Relational Data Model (Normalized OLTP)

The operational database represents an enterprise transaction processing system. It enforces strict referential integrity, non-null primary keys, and chronological accounting rules.

```mermaid
erDiagram
    SUPPLIERS ||--o{ PURCHASE_RECEIPTS : "supplies"
    PURCHASE_RECEIPTS ||--|{ PURCHASE_RECEIPT_ITEMS : "contains"
    PRODUCTS ||--o{ PURCHASE_RECEIPT_ITEMS : "received_as"
    PRODUCTS ||--o{ SALES_INVOICE_ITEMS : "sold_as"
    PRODUCTS ||--o{ INVENTORY_LEDGER : "tracked_in"
    PRODUCTS ||--o{ INVENTORY_LAYERS : "aged_in"
    PRODUCTS ||--o{ UNFULFILLED_ORDERS : "demanded_as"
    CUSTOMERS ||--o{ SALES_INVOICES : "purchases"
    SALES_INVOICES ||--|{ SALES_INVOICE_ITEMS : "bills"
    SALES_INVOICES ||--o{ PAYMENT_ALLOCATIONS : "settled_by"
    CUSTOMER_PAYMENTS ||--|{ PAYMENT_ALLOCATIONS : "allocates_to"
    CUSTOMERS ||--o{ CUSTOMER_PAYMENTS : "pays"
    CUSTOMERS ||--o{ UNFULFILLED_ORDERS : "orders"

    SUPPLIERS {
        string supplier_id PK
        string supplier_name
        string supplier_type
        string city
        string state
        string state_code
        string gstin
        int lead_time_days
        int payment_terms_days
        decimal quality_rating
        boolean is_active
    }

    CUSTOMERS {
        string customer_id PK
        string customer_name
        string trade_name
        string customer_channel
        string customer_tier
        string contact_person
        string phone_number
        string email
        string city
        string state
        string state_code
        string pincode
        string gstin
        decimal credit_limit_inr
        int credit_terms_days
        boolean is_active
    }

    PRODUCTS {
        string sku_id PK
        string sku_code UK
        string product_name
        string grade_code
        string grade_category
        string kernel_type
        int count_per_pound_min
        int count_per_pound_max
        string packaging_type
        decimal unit_weight_kg
        decimal standard_cost_inr
        decimal base_list_price_inr
        decimal target_margin_pct
        decimal gst_rate_pct
        string hsn_code
        decimal reorder_level_kg
        decimal safety_stock_kg
        boolean is_active
    }

    PURCHASE_RECEIPTS {
        string receipt_id PK
        string po_number
        string supplier_id FK
        date order_date
        date receipt_date
        string supplier_invoice_no
        decimal total_quantity_kg
        decimal subtotal_amount
        decimal freight_charges
        decimal handling_charges
        decimal gst_amount
        decimal total_receipt_amount
        string payment_status
    }

    PURCHASE_RECEIPT_ITEMS {
        string receipt_item_id PK
        string receipt_id FK
        string sku_id FK
        decimal quantity_kg
        decimal base_unit_price
        decimal base_amount
        decimal allocated_freight
        decimal allocated_handling
        decimal landed_cost_amount
        decimal landed_unit_cost
        decimal gst_rate_pct
        decimal gst_amount
    }

    SALES_INVOICES {
        string invoice_id PK
        string invoice_number UK
        string customer_id FK
        date invoice_date
        date due_date
        int payment_terms_days
        decimal total_quantity_kg
        decimal gross_subtotal
        decimal discount_amount
        decimal net_taxable_amount
        decimal cgst_amount
        decimal sgst_amount
        decimal igst_amount
        decimal total_gst_amount
        decimal total_invoice_amount
    }

    SALES_INVOICE_ITEMS {
        string invoice_item_id PK
        string invoice_id FK
        string sku_id FK
        decimal quantity_kg
        decimal unit_list_price
        decimal gross_amount
        decimal discount_pct
        decimal discount_amount
        decimal net_taxable_amount
        decimal unit_cost_mac
        decimal total_cogs_amount
        decimal line_gross_profit
        decimal gst_rate_pct
        decimal gst_amount
    }

    CUSTOMER_PAYMENTS {
        string payment_id PK
        string customer_id FK
        date payment_date
        decimal payment_amount
        string payment_mode
        string reference_number
        decimal unallocated_amount
    }

    PAYMENT_ALLOCATIONS {
        string allocation_id PK
        string payment_id FK
        string invoice_id FK
        string customer_id FK
        date allocation_date
        decimal allocated_amount
    }

    INVENTORY_LEDGER {
        string entry_id PK
        int sequence_no UK
        datetime transaction_timestamp
        string transaction_type
        string reference_type
        string reference_id
        string reference_item_id
        string sku_id FK
        decimal quantity_in_kg
        decimal quantity_out_kg
        decimal balance_qty_kg
        decimal transaction_unit_cost
        decimal inventory_value
        decimal moving_avg_cost
    }

    INVENTORY_LAYERS {
        string layer_id PK
        string receipt_id FK
        date receipt_date
        string supplier_id FK
        string sku_id FK
        decimal initial_qty_kg
        decimal remaining_qty_kg
        decimal landed_unit_cost
        boolean is_depleted
    }

    UNFULFILLED_ORDERS {
        string unmet_id PK
        date order_date
        string customer_id FK
        string sku_id FK
        decimal requested_qty_kg
        decimal fulfilled_qty_kg
        decimal unmet_qty_kg
        string reason_code
    }
```

---

## 4. Analytical Dimensional Model (Star Schema)

For Power BI reporting and high-speed analytical querying, the normalized schema is transformed into a Kimball-style dimensional star schema with single-direction 1:N relationships.

```mermaid
flowchart TD
    subgraph Facts["Fact Tables (Grain & Metrics)"]
        FS["fact_sales_item<br/>(Grain: Sales invoice line item)"]
        FP["fact_purchase_item<br/>(Grain: Purchase receipt line item)"]
        FI["fact_inventory_daily<br/>(Grain: Daily SKU stock snapshot)"]
        FAR["fact_ar_aging_monthly<br/>(Grain: Month-end open invoice balance)"]
        FUD["fact_unmet_demand<br/>(Grain: Unfulfilled order line)"]
        FSA["fact_stock_age_monthly<br/>(Grain: Month-end batch layer age)"]
    end

    subgraph Dimensions["Conformed Dimensions"]
        DD["dim_date<br/>(Date Key, Year, Month, Trading Season)"]
        DP["dim_product<br/>(SKU, Grade, Category, Pack Format)"]
        DC["dim_customer<br/>(Customer, Channel, Tier, City, State)"]
        DS["dim_supplier<br/>(Supplier, Type, City, State, Rating)"]
        DG["dim_geography<br/>(City, State, Region, Distance Zone)"]
    end

    DD -->|1:N| FS
    DP -->|1:N| FS
    DC -->|1:N| FS
    DG -->|1:N| FS

    DD -->|1:N| FP
    DP -->|1:N| FP
    DS -->|1:N| FP
    DG -->|1:N| FP

    DD -->|1:N| FI
    DP -->|1:N| FI

    DD -->|1:N| FAR
    DC -->|1:N| FAR

    DD -->|1:N| FUD
    DP -->|1:N| FUD
    DC -->|1:N| FUD

    DD -->|1:N| FSA
    DP -->|1:N| FSA
```

---

## 5. Inventory Valuation, Stockout Policy & Cost Accounting Logic

### 5.1 Landed Purchase Cost Allocation & Freight Plug
Freight and handling are apportioned strictly on a **weight (kg) basis**. To prevent floating-point rounding leakage, an exact residual plug is applied to the final line item of each receipt:

For purchase receipt $R$ with total weight $W_R = \sum_{i=1}^N Q_i$:
- For lines $i = 1$ to $N - 1$:
  $$\text{Allocated Freight}_i = \text{round}\left( \text{Receipt Freight} \times \frac{Q_i}{W_R}, 2 \right)$$
  $$\text{Allocated Handling}_i = \text{round}\left( \text{Receipt Handling} \times \frac{Q_i}{W_R}, 2 \right)$$
- For the final line $N$:
  $$\text{Allocated Freight}_N = \text{Receipt Freight} - \sum_{i=1}^{N-1} \text{Allocated Freight}_i$$
  $$\text{Allocated Handling}_N = \text{Receipt Handling} - \sum_{i=1}^{N-1} \text{Allocated Handling}_i$$

This guarantees:
$$\sum_{i=1}^N \text{Allocated Freight}_i == \text{Receipt Freight} \quad \text{and} \quad \sum_{i=1}^N \text{Allocated Handling}_i == \text{Receipt Handling}$$

$$\text{Landed Cost Amount}_i = (Q_i \times P_{\text{base}, i}) + \text{Allocated Freight}_i + \text{Allocated Handling}_i$$
$$\text{Landed Unit Cost}_i = \text{round}\left( \frac{\text{Landed Cost Amount}_i}{Q_i}, 4 \right)$$

### 5.2 Closed-System Moving Weighted-Average Cost (MAC)
The perpetual inventory ledger maintains both physical quantity and capitalized valuation:
1. **`OPENING_BALANCE` ($t = 0$):**
   $$\text{qty}_0 = Q_{\text{initial}}, \quad \text{value}_0 = Q_{\text{initial}} \times \text{standard\_cost}, \quad \text{mac}_0 = \text{standard\_cost}$$
2. **`INWARD_RECEIPT`:**
   $$\text{qty}_{\text{new}} = \text{qty}_{\text{prev}} + Q_{\text{in}}$$
   $$\text{value}_{\text{new}} = \text{value}_{\text{prev}} + \text{landed\_cost\_amount}$$
   $$\text{mac}_{\text{new}} = \text{round}\left( \frac{\text{value}_{\text{new}}}{\text{qty}_{\text{new}}}, 4 \right)$$
3. **`OUTWARD_SALE`:**
   $$\text{cogs} = \text{round}(Q_{\text{out}} \times \text{mac}_{\text{prev}}, 2)$$
   $$\text{qty}_{\text{new}} = \text{qty}_{\text{prev}} - Q_{\text{out}}$$
   $$\text{value}_{\text{new}} = \text{value}_{\text{prev}} - \text{cogs}$$
   $$\text{mac}_{\text{new}} = \text{mac}_{\text{prev}}$$
4. **`ADJUSTMENT_SHRINKAGE`:**
   Quarterly natural moisture loss is recorded at $0.25\%$ of current balance:
   $$\text{shrinkage\_loss} = \text{round}(Q_{\text{shrink}} \times \text{mac}_{\text{prev}}, 2)$$
   $$\text{qty}_{\text{new}} = \text{qty}_{\text{prev}} - Q_{\text{shrink}}$$
   $$\text{value}_{\text{new}} = \text{value}_{\text{prev}} - \text{shrinkage\_loss}$$
   $$\text{mac}_{\text{new}} = \text{mac}_{\text{prev}}$$

### 5.3 Stockout Policy & Unmet Demand Recording
- **Non-Negative Stock Rule:** On-hand physical stock is strictly forbidden from dropping below zero ($Q_{\text{balance}} \ge 0$).
- **Single Gated Fulfillment Policy:** When a customer order requests $Q_{\text{order}}$:
  - If $Q_{\text{balance}} \ge Q_{\text{order}}$, full quantity is supplied ($Q_{\text{supplied}} = Q_{\text{order}}$).
  - If $0 < Q_{\text{balance}} < Q_{\text{order}}$, partial quantity is supplied ($Q_{\text{supplied}} = Q_{\text{balance}}$), and unmet quantity $Q_{\text{unmet}} = Q_{\text{order}} - Q_{\text{supplied}}$ is recorded in `unfulfilled_orders`.
  - If $Q_{\text{balance}} == 0$, no sales invoice is generated ($Q_{\text{supplied}} = 0$), and the entire order $Q_{\text{unmet}} = Q_{\text{order}}$ is recorded in `unfulfilled_orders`.
- **Fulfillment Metrics Enabled:** This enables measuring both **Stockout Rate** ($\text{SKU-Days with } Q_{\text{balance}} = 0$) and **Order Fill Rate** ($\sum Q_{\text{supplied}} / \sum Q_{\text{requested}}$), surfacing the exact festive stockout challenges described in the business brief!

### 5.4 Physical Age Tracking via FIFO Quantity Layers
To answer the management question *"Are high-value whole kernels ageing beyond 60 days?"*, an independent layer table (`inventory_layers`) tracks remaining physical kilograms by receipt date and supplier. When sales occur, layer quantities are consumed in FIFO sequence. Financial valuation remains strictly weighted average (MAC), avoiding methodology conflicts.

---

## 6. Accounts Receivable & Cash Flow Logic

### 6.1 FIFO Allocation & Payment Integrity
- Customer payments are applied against open invoices in strict chronological order (`invoice_date ASC`).
- Validation rules enforced:
  - `payment_amount == sum(allocated_amount) + unallocated_amount`
  - An allocation may settle only an invoice of the same customer (`payment.customer_id == invoice.customer_id`).
  - `allocation_date >= invoice_date` and `allocation_date >= payment_date`.
  - Unique constraint on `(payment_id, invoice_id)`.

### 6.2 As-Of Historical Receivables Reconstruction
Outstanding AR for invoice $j$ at historical date $T$ is computed dynamically:
$$\text{AR}_j(T) = \begin{cases} 
0, & \text{if } \text{invoice\_date}_j > T \\
\text{total\_invoice\_amount}_j - \sum_{\text{alloc\_date} \le T} \text{allocated\_amount}, & \text{if } \text{invoice\_date}_j \le T
\end{cases}$$

This ensures that historical month-end DSO and aging analyses are mathematically accurate across the 2023–2025 timeline.

---

## 7. Synthetic Data Generation Strategy

### 7.1 Scope & Determinism Targets
- **Time Horizon:** January 1, 2023 to December 31, 2025 (1,096 days).
- **Random Seed:** Strict pseudo-random generation anchored to `SEED = 42`.
- **Target Scale:**
  - **Customers:** 85 accounts across 5 trade channels.
  - **Suppliers:** 18 processing units and port import houses.
  - **Product SKUs:** 14 commercially realistic SKUs.
  - **Sales Invoices:** ~3,100 invoices.
  - **Sales Line Items:** ~7,800 order items.
  - **Purchase Receipts:** ~520 inward consignment receipts.
  - **Purchase Line Items:** ~1,450 inward batch items.
  - **Payment Transactions:** ~3,800 settlement receipts.

### 7.2 Grade Mix & Calibrated Realized Margins
All catalog list prices, benchmark standard costs, and discount caps are calibrated so that after standard trade discounts ($1.5\% - 5.5\%$) and inward freight/handling burden ($1.8\% - 2.5\%$), the quantity-weighted realized gross margin lands in the published target band of **$12.50\% - 14.50\%$**:
- **Standard Wholes (W240, W320):** ~38% volume mix, target realized margin 12.5%–14.0%.
- **Brokens & Splits (JH, LWP, SWP, BB, SS):** ~42% volume mix, target realized margin 9.5%–11.5%.
- **Premium Wholes (W180, W210):** ~10% volume mix, target realized margin 16.0%–19.0%.
- **Economy Wholes (W450, SW320):** ~7% volume mix, target realized margin 11.0%–13.0%.
- **Retail & Value-Added (W320-RET, W240-RET, ROAST-W320):** ~3% volume mix, target realized margin 16.0%–20.0%.

---

## 8. Data Quality & Reconciliation Test Suite

The automated test suite (`tests/test_validation.py`) enforces strict zero-tolerance verification:

| Test ID | Test Category | Mathematical Assertion / Verification Logic | Tolerance Threshold |
| :--- | :--- | :--- | :--- |
| **TEST-01** | **Referential Integrity** | $\text{Count}(\text{FK} \notin \text{PK}) == 0$ across all tables | 0 orphans allowed |
| **TEST-02** | **No Negative Stock** | $\min(\text{balance\_qty\_kg}) \ge 0$ for all ledger entries | Strict $\ge 0.00\text{ kg}$ |
| **TEST-03** | **Monthly Quantity Ledger** | $\text{Closing} - (\text{Opening} + \text{Inward} - \text{Outward} - \text{Shrinkage}) == 0$ | $\pm 0.001\text{ kg}$ |
| **TEST-04** | **Monthly Value Ledger** | $\text{Closing Val} - (\text{Opening Val} + \text{Inward Val} - \text{Sales COGS} - \text{Shrinkage Loss}) == 0$ | $\pm 0.01\text{ INR}$ |
| **TEST-05** | **Freight & Handling Plug** | $\sum \text{allocated\_freight} == \text{header freight}$ and $\sum \text{allocated\_handling} == \text{header handling}$ | $\pm 0.00\text{ INR}$ |
| **TEST-06** | **Invoice Cross-Foot** | Lines sum to header for gross, discount, net taxable, CGST, SGST, IGST, total | $\pm 0.01\text{ INR}$ |
| **TEST-07** | **Tax Rule Exclusivity** | Intra-state ($\text{State} = 27$): $\text{IGST} == 0$. Inter-state: $\text{CGST} == 0, \text{SGST} == 0$ | 100% compliance |
| **TEST-08** | **COGS & MAC Linkage** | Sale line $\text{COGS} == \text{round}(\text{quantity} \times \text{MAC}_{\text{prior to sale}}, 2)$ | $\pm 0.01\text{ INR}$ |
| **TEST-09** | **Payment Allocation Integrity**| $\text{Payment} == \sum \text{Allocated} + \text{Unallocated}$, allocations settle only same customer | $\pm 0.01\text{ INR}$ |
| **TEST-10** | **As-Of AR Balance** | $\sum \text{Invoiced} - \sum \text{Allocated} == \sum \text{Current Balance}$ | $\pm 0.01\text{ INR}$ |
| **TEST-11** | **Realized Margin Calibration** | Quantity-weighted realized gross margin falls within $12.50\% - 14.50\%$ | True |
| **TEST-12** | **Deterministic Reproducibility**| Two consecutive generator runs produce bit-identical CSV outputs | Identical hash |

---

## 9. Phased Implementation Roadmap

- **Phase 1: Foundation & Synthetic Engine (Current Phase):**
  - Project directory structure & `requirements.txt`.
  - Harmonized documentation (`PROJECT_BLUEPRINT.md`, `DATA_DICTIONARY.md`, `BUSINESS_RULES.md`, `KPI_DEFINITIONS.md`).
  - Deterministic generator with chronological state machine (`src/generator/`).
  - Automated data cleaning engine (`src/cleaning/`).
  - SQLite database DDL & loader (`src/database/`).
  - Automated validation test suite (`tests/test_validation.py`).
  - Data profiling report (`reports/data_profiling_report.md`).
- **Phase 2: SQL Transformations & Analytical Star Schema Views.**
- **Phase 3: Independent Microsoft Excel Reconciliation Model.**
- **Phase 4: Power BI Semantic Modeling & DAX Measures.**
- **Phase 5: Executive Portfolio Packaging & GitHub README.**
