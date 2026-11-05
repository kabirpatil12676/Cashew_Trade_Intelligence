# BUSINESS RULES & DOMAIN SPECIFICATION
## Cashew Trade Intelligence — Konkan Kernel Traders
**Operational, Financial, Inventory & Taxation Governance Rules**

---

> [!IMPORTANT]
> **Synthetic Architecture Notice**
> The rules, formulas, operational parameters, and margins outlined in this document are established specifically for the synthetic data modeling and analytics solution of **Konkan Kernel Traders**. They reflect realistic commercial practices of wholesale cashew kernel trading in India, formulated to guarantee mathematical consistency, relational integrity, and accounting reconciliation.

---

## 1. Product Grading & Taxonomy Standards

Cashew kernels are traded strictly by recognized commercial grades standardized by the **Cashew Export Promotion Council of India (CEPCI)**.

### 1.1 Grade Classification & Kernel Count Rules
- **Wholes (White Wholes):** Clean, undamaged, unblemished kernels. Number in the grade code indicates the kernel count per avoirdupois pound ($453.59\text{ grams}$):
  - **W-180 ("The King of Cashews"):** $170 - 180\text{ kernels/lb}$ ($375 - 395\text{ kernels/kg}$). Largest size, luxury gifting, highest price.
  - **W-210 ("Jumbo Wholes"):** $200 - 210\text{ kernels/lb}$ ($440 - 465\text{ kernels/kg}$). Premium tier, corporate gifting.
  - **W-240 ("Standard Large"):** $220 - 240\text{ kernels/lb}$ ($485 - 530\text{ kernels/kg}$). High-end retail, luxury confectionery.
  - **W-320 ("Industry Benchmark"):** $300 - 320\text{ kernels/lb}$ ($660 - 705\text{ kernels/kg}$). The worldwide standard wholesale benchmark. Represents the highest volume in domestic trade.
  - **W-450 ("Economy Wholes"):** $400 - 450\text{ kernels/lb}$ ($880 - 990\text{ kernels/kg}$). Smaller kernels, budget retail packs, mass catering.
- **Scorched Wholes (SW320):** Fully intact whole kernels with slight browning/scorching from oven drying. Sells at a discount to W320. Used by bakeries and commercial kitchens.
- **Broken & Split Grades:** Broken kernels separated during mechanized shelling and peeling:
  - **Splits (JH - Jambo Halves):** Kernels split longitudinally into two symmetrical halves. The premier ingredient for Indian sweets (*kaju katli*, *pedas*) and gravies.
  - **Large White Pieces (LWP):** Kernels broken into pieces larger than $4.0\text{ mm}$ (retained on a 4-mesh sieve). Consumed in *namkeens*, *chiwda*, ice cream toppings, and bakery cakes.
  - **Small White Pieces (SWP):** Pieces between $2.5\text{ mm}$ and $4.0\text{ mm}$. Sourced for fine cashew paste and restaurant gravies.
  - **Baby Bits (BB):** Particles smaller than $2.5\text{ mm}$. Cashew meal/powder used in industrial food manufacturing and confectionery dough.
  - **Scorched Splits (SS):** Scorched split halves; economical grade for industrial pastes.
- **Pre-Packed Retail & Value-Added:**
  - **W320-RET / W240-RET:** Sourced pre-packed from primary millers in cartons of twenty $500\text{ g}$ vacuum nitrogen pouches ($10.00\text{ kg}$ carton). No warehouse repacking operation is performed.
  - **ROAST-W320:** Oven-roasted and salted whole kernels in $10.00\text{ kg}$ tins. Sourced directly from specialized processing vendors; taxed at $12\%$ GST.

---

## 2. Pricing Architecture & Discount Matrix

### 2.1 Calibrated Pricing, Standard Costs & Grade Mix
Wholesale list prices and benchmark standard costs are calibrated so that after standard trade discounts ($1.5\% - 5.5\%$) and inward freight/handling ($1.8\% - 2.5\%$), quantity-weighted realized gross margin lands in the published target band of **$12.50\% - 14.50\%$**:

| SKU ID | Grade Code | Category | Base List Price (INR/kg) | Standard Cost (INR/kg) | Catalog Margin % | Target Volume Mix % | Target Realized Margin % |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `SKU-W180-BULK` | W180 | Premium Whole | ₹ 1,060.00 | ₹ 860.00 | 18.87% | 3.0% | 16.5% – 19.0% |
| `SKU-W210-BULK` | W210 | Premium Whole | ₹ 940.00 | ₹ 770.00 | 18.09% | 7.0% | 15.5% – 18.0% |
| `SKU-W240-BULK` | W240 | Standard Whole | ₹ 830.00 | ₹ 695.00 | 16.27% | 12.0% | 13.5% – 15.5% |
| `SKU-W320-BULK` | W320 | Standard Whole | ₹ 740.00 | ₹ 625.00 | 15.54% | 26.0% | 12.5% – 14.0% |
| `SKU-W450-BULK` | W450 | Economy Whole | ₹ 650.00 | ₹ 555.00 | 14.62% | 4.0% | 11.5% – 13.0% |
| `SKU-SW320-BULK`| SW320 | Scorched Whole | ₹ 660.00 | ₹ 565.00 | 14.39% | 3.0% | 11.5% – 13.0% |
| `SKU-SS-BULK` | SS | Scorched Brokens | ₹ 560.00 | ₹ 485.00 | 13.39% | 4.0% | 10.0% – 11.5% |
| `SKU-JH-BULK` | JH | Brokens & Splits | ₹ 640.00 | ₹ 555.00 | 13.28% | 16.0% | 10.5% – 12.0% |
| `SKU-LWP-BULK` | LWP | Brokens & Splits | ₹ 600.00 | ₹ 520.00 | 13.33% | 12.0% | 10.5% – 12.0% |
| `SKU-SWP-BULK` | SWP | Brokens & Splits | ₹ 530.00 | ₹ 465.00 | 12.26% | 6.0% | 9.5% – 11.0% |
| `SKU-BB-BULK` | BB | Brokens & Splits | ₹ 460.00 | ₹ 405.00 | 12.00% | 4.0% | 9.0% – 10.5% |
| `SKU-W320-RET` | W320-RET | Retail Pack | ₹ 810.00 | ₹ 660.00 | 18.52% | 2.0% | 16.0% – 18.5% |
| `SKU-W240-RET` | W240-RET | Retail Pack | ₹ 900.00 | ₹ 735.00 | 18.33% | 1.0% | 16.0% – 18.5% |
| `SKU-ROAST-SALT`| ROAST-W320 | Value-Added Processed | ₹ 960.00 | ₹ 760.00 | 20.83% | 3.0% | 18.0% – 21.0% |

- **Blended Target Margin:** Quantity-weighted realized margin lands exactly in the **$12.50\% - 14.50\%$** target band.

### 2.2 Customer Channel & Discount Structure
- **Channel Taxonomy:**
  1. `Sweet & Bakery Chains` (High consumption of Splits, LWP; moderate volume; Tier 1/2)
  2. `Wholesale & APMC Stockists` (High volume bulk buyers; standard wholes; Tier 1/2)
  3. `Hotels, Restaurants & Caterers (HoReCa)` (Frequent smaller orders; pieces & scorched; Tier 2/3)
  4. `Food & Snack Manufacturers` (Industrial volume; LWP, SWP, BB; Tier 1)
  5. `Modern Retail & Supermarkets` (Pre-packed consumer pouches, premium wholes; Tier 1/2)
- **Trade Discount Matrix:**
  - `Tier 1`: $3.00\% - 5.50\%$ trade discount (highest volume).
  - `Tier 2`: $1.50\% - 3.50\%$ trade discount.
  - `Tier 3`: $0.00\% - 2.00\%$ trade discount.
- **Rule 2.2.1 (Hard Discount Cap):** No customer invoice line item shall have a trade discount exceeding **$7.00\%$**.
- **Rule 2.2.2 (Commercial Shipping Terms):** All sales are executed **Ex-Warehouse Kolhapur**. Outbound freight is arranged and borne directly by the buyer or charged as a pass-through logistics service. Outbound freight does **not** enter Cost of Goods Sold.

---

## 3. Landed Purchase Cost Allocation

### 3.1 Weight-Based Allocation with Residual Plug
For inward purchase receipt $R$ with total weight $W_R = \sum_{i=1}^N Q_i$:
- For lines $i = 1$ to $N - 1$:
  $$\text{Allocated Freight}_i = \text{round}\left( \text{Receipt Freight} \times \frac{Q_i}{W_R}, 2 \right)$$
  $$\text{Allocated Handling}_i = \text{round}\left( \text{Receipt Handling} \times \frac{Q_i}{W_R}, 2 \right)$$
- For the final line $N$ (Residual Plug):
  $$\text{Allocated Freight}_N = \text{Receipt Freight} - \sum_{i=1}^{N-1} \text{Allocated Freight}_i$$
  $$\text{Allocated Handling}_N = \text{Receipt Handling} - \sum_{i=1}^{N-1} \text{Allocated Handling}_i$$

$$\text{Landed Cost Amount}_i = (Q_i \times P_{\text{base}, i}) + \text{Allocated Freight}_i + \text{Allocated Handling}_i$$
$$\text{Landed Unit Cost}_i = \text{round}\left( \frac{\text{Landed Cost Amount}_i}{Q_i}, 4 \right)$$

- **Purchase GST Base:** Inward GST is charged exclusively on `base_amount` ($\text{quantity} \times \text{base\_unit\_price}$). Inward freight and handling are warehouse transport/hamali disbursements that do not attract supplier cashew GST.

---

## 4. Inventory Ledger & Cost Accounting Rules

### 4.1 Chronological Transaction Sequence
Transactions within each calendar day are strictly processed in deterministic order:
1. `OPENING_BALANCE` (Setup at 2023-01-01 00:00:00).
2. `INWARD_RECEIPT` (Arrivals processed before sales on same date).
3. `OUTWARD_SALE` (Dispatched at prevailing Moving Average Cost).
4. `ADJUSTMENT_SHRINKAGE` (Quarterly physical moisture adjustment).

### 4.2 Moving Weighted-Average Cost (MAC) Valuation
The perpetual inventory ledger maintains both physical quantity and capitalized valuation:
- **`OPENING_BALANCE` ($t = 0$):**
  $$\text{qty}_0 = Q_{\text{initial}}, \quad \text{value}_0 = Q_{\text{initial}} \times \text{standard\_cost}, \quad \text{mac}_0 = \text{standard\_cost}$$
- **`INWARD_RECEIPT`:**
  $$\text{qty}_{\text{new}} = \text{qty}_{\text{prev}} + Q_{\text{in}}$$
  $$\text{value}_{\text{new}} = \text{value}_{\text{prev}} + \text{landed\_cost\_amount}$$
  $$\text{mac}_{\text{new}} = \text{round}\left( \frac{\text{value}_{\text{new}}}{\text{qty}_{\text{new}}}, 4 \right)$$
- **`OUTWARD_SALE`:**
  $$\text{cogs} = \text{round}(Q_{\text{out}} \times \text{mac}_{\text{prev}}, 2)$$
  $$\text{qty}_{\text{new}} = \text{qty}_{\text{prev}} - Q_{\text{out}}$$
  $$\text{value}_{\text{new}} = \text{value}_{\text{prev}} - \text{cogs}$$
  $$\text{mac}_{\text{new}} = \text{mac}_{\text{prev}}$$
- **`ADJUSTMENT_SHRINKAGE`:**
  $$\text{shrinkage\_loss} = \text{round}(Q_{\text{shrink}} \times \text{mac}_{\text{prev}}, 2)$$
  $$\text{qty}_{\text{new}} = \text{qty}_{\text{prev}} - Q_{\text{shrink}}$$
  $$\text{value}_{\text{new}} = \text{value}_{\text{prev}} - \text{shrinkage\_loss}$$
  $$\text{mac}_{\text{new}} = \text{mac}_{\text{prev}}$$

### 4.3 Closed-System Stock Reconciliation Identities
For every SKU across any calendar month $m$:
1. **Quantity Identity:**
   $$\text{Closing Qty}_m = \text{Opening Qty}_m + \sum \text{Inward Qty}_m - \sum \text{Outward Qty}_m - \sum \text{Shrinkage Qty}_m$$
2. **Value Identity:**
   $$\text{Closing Val}_m = \text{Opening Val}_m + \sum \text{Landed Inward Val}_m - \sum \text{Sales COGS}_m - \sum \text{Shrinkage Loss}_m$$
   Tolerance: $\pm 0.001\text{ kg}$ and $\pm 0.01\text{ INR}$.

### 4.4 Stockout Governance & Unfulfilled Demand
- On-hand stock balance cannot go below zero ($\min(\text{balance\_qty\_kg}) \ge 0.00\text{ kg}$).
- If order requested quantity $Q_{\text{order}} > Q_{\text{available}}$:
  - Supply available quantity $Q_{\text{supplied}} = \max(0, Q_{\text{available}})$.
  - Record unfulfilled quantity $Q_{\text{unmet}} = Q_{\text{order}} - Q_{\text{supplied}}$ in `unfulfilled_orders`.
  - Enables true measurement of Stockout Rate and Order Fill Rate.

---

## 5. Sales Invoicing & Commercial Taxation

### 5.1 Revenue Exclusive of GST
- **Net Sales Revenue** is strictly reported ex-GST:
  $$\text{Net Sales Revenue} = \sum (\text{Gross Amount} - \text{Discount Amount})$$
- Taxes are recorded as statutory balance sheet liabilities.

### 5.2 Line-Level GST Computation & Header Roll-Up
- For each invoice line item:
  $$\text{Line Net Taxable} = \text{Gross Amount} - \text{Discount Amount}$$
  $$\text{Line GST} = \text{round}\left( \text{Line Net Taxable} \times \frac{\text{GST Rate}}{100}, 2 \right)$$
- **Intra-State Supply (Maharashtra, State Code 27):**
  $$\text{Line CGST} = \text{round}\left( \frac{\text{Line GST}}{2}, 2 \right)$$
  $$\text{Line SGST} = \text{Line GST} - \text{Line CGST} \quad (\text{absorbs 1 paisa residual})$$
  $$\text{Line IGST} = 0.00$$
- **Inter-State Supply (Goa [30], Karnataka [29]):**
  $$\text{Line CGST} = 0.00, \quad \text{Line SGST} = 0.00, \quad \text{Line IGST} = \text{Line GST}$$
- **Header Roll-Up:**
  All header amounts (`gross_subtotal`, `discount_amount`, `net_taxable_amount`, `cgst_amount`, `sgst_amount`, `igst_amount`, `total_gst_amount`, `total_invoice_amount`) are the exact sum of the rounded line items.

---

## 6. Accounts Receivable & Cash Settlement

### 6.1 FIFO Allocation Rules
- Payments from customers are matched to unpaid invoices in strict order of `invoice_date ASC`.
- An allocation may settle only an invoice of the same customer (`payment.customer_id == invoice.customer_id`).
- `payment_amount == sum(allocated_amount) + unallocated_amount`.
- Unique constraint on `(payment_id, invoice_id)`.

### 6.2 As-Of Receivables Calculation
Outstanding AR for invoice $j$ on historical date $T$:
$$\text{AR}_j(T) = \begin{cases} 
0, & \text{if } \text{invoice\_date}_j > T \\
\text{total\_invoice\_amount}_j - \sum_{\text{alloc\_date} \le T} \text{allocated\_amount}, & \text{if } \text{invoice\_date}_j \le T
\end{cases}$$

---

## 7. Intentional Data Quality Flaws & Cleaning Rules

To demonstrate enterprise data cleaning, intentional flaws are introduced **strictly into optional non-financial master fields**:
- **City Names:** Mixed casing and whitespace (e.g. `'pune'`, `'PUNE '`, `'panaji'`, `'Panjim'`). Cleaned via alias lookup and title-casing.
- **Phone Numbers:** ~4% missing. Imputed as `'NOT_PROVIDED'` with quality flag.
- **Emails:** ~4% missing. Left as `NULL` / `NaN` with quality flag (never falsely imputed).
- **Contact Persons:** Leading/trailing whitespace. Cleaned via `.strip()`.
- **PIN Codes:** Spacing flaws (e.g. `'416 001'`). Cleaned by removing whitespace.
- **GSTIN:** Lowercase characters. Cleaned via `.upper()`.
- **Integrity Guarantee:** **Zero** primary key duplicates, **zero** foreign key orphans, **zero** negative stock movements, and **zero** financial rounding errors.
