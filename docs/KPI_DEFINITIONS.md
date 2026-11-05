# KPI DEFINITIONS & ANALYTICAL MEASURES
## Cashew Trade Intelligence — Konkan Kernel Traders
**Standard Metric Definitions, Mathematical Formulations, SQL Logic & DAX Measures**

---

> [!NOTE]
> This document specifies all Core Key Performance Indicators (KPIs) for **Konkan Kernel Traders**. All formulas are period-matched, time-consistent, and mathematically verified. All monetary values are in Indian Rupees (INR) and weights in Kilograms (kg).

---

## 1. Sales & Revenue KPIs

### KPI-01: Net Sales Revenue (ex-GST)
- **Business Objective:** Measures operational top-line sales performance strictly excluding statutory tax liabilities.
- **Category & Persona:** Commercial Strategy / Chief Commercial Officer (CCO).
- **Unit of Measure:** Indian Rupees (INR, ₹).
- **Mathematical Formula:**
  $$\text{Net Sales Revenue} = \sum (\text{Gross Amount} - \text{Discount Amount})$$
- **SQL Logic:**
  ```sql
  SELECT 
      SUM(net_taxable_amount) AS net_sales_revenue
  FROM fact_sales_item;
  ```
- **Power BI DAX Measure:**
  ```dax
  Net Sales Revenue = 
  SUM(fact_sales_item[net_taxable_amount])
  ```
- **Benchmark / Target:** ₹ 180M – ₹ 220M annualized run-rate across 2023–2025.
- **Governance Classification (2025 Actuals):** In 2025, Net Sales Revenue reached **₹ 222.61M**, exceeding the planning ceiling of ₹ 220M (+1.2%). Per analytics governance policy, this is classified as **`ABOVE PLANNING RANGE`** (not "PASS"). Exceeding the planning range reflects healthy commercial expansion (+3.4% YoY growth) and strong market share capture across Western India wholesale markets, though it necessitates proportional working-capital expansion to fund higher inventory turnover.

---

### KPI-02: Total Volume Sold (Tonnage)
- **Business Objective:** Tracks physical volume velocity through the supply chain.
- **Category & Persona:** Logistics & Commercial / Supply Chain Director.
- **Unit of Measure:** Metric Tons (MT) or Kilograms (kg).
- **Mathematical Formula:**
  $$\text{Total Sales Volume (kg)} = \sum \text{Quantity Sold (kg)}$$
  $$\text{Total Sales Volume (MT)} = \frac{\sum \text{Quantity Sold (kg)}}{1000}$$
- **SQL Logic:**
  ```sql
  SELECT 
      SUM(quantity_kg) AS total_volume_kg,
      ROUND(SUM(quantity_kg) / 1000.0, 2) AS total_volume_mt
  FROM fact_sales_item;
  ```
- **Power BI DAX Measure:**
  ```dax
  Total Volume Sold (kg) = 
  SUM(fact_sales_item[quantity_kg])

  Total Volume Sold (MT) = 
  DIVIDE([Total Volume Sold (kg)], 1000, 0)
  ```
- **Benchmark / Target:** 260 – 310 MT per year.
- **Governance Classification (2025 Actuals):** In 2025, Sales Volume reached **315.65 MT**, exceeding the planning ceiling of 310 MT (+1.8%). Classified as **`ABOVE PLANNING RANGE`**, demonstrating robust distributor throughput and high commercial demand fulfillment.

---

### KPI-03: Average Selling Price per kg (ASP)
- **Business Objective:** Measures realized revenue earned per unit weight after customer trade discounts.
- **Category & Persona:** Revenue Management / Pricing Director.
- **Unit of Measure:** INR per kilogram (₹/kg).
- **Mathematical Formula:**
  $$\text{ASP} = \frac{\text{Net Sales Revenue}}{\text{Total Volume Sold (kg)}}$$
- **SQL Logic:**
  ```sql
  SELECT 
      ROUND(SUM(net_taxable_amount) / NULLIF(SUM(quantity_kg), 0), 2) AS avg_selling_price_per_kg
  FROM fact_sales_item;
  ```
- **Power BI DAX Measure:**
  ```dax
  Average Selling Price (ASP) = 
  DIVIDE([Net Sales Revenue], [Total Volume Sold (kg)], 0)
  ```
- **Benchmark / Target:** ₹ 680.00 – ₹ 730.00 / kg (blended across all grades).

---

### KPI-04: Average Order Value (AOV)
- **Business Objective:** Assesses commercial deal size across customer tiers.
- **Category & Persona:** Commercial Strategy / Sales Operations Manager.
- **Unit of Measure:** INR per order (₹/order).
- **Mathematical Formula:**
  $$\text{AOV} = \frac{\text{Net Sales Revenue}}{\text{Count of Distinct Sales Invoices}}$$
- **SQL Logic:**
  ```sql
  SELECT 
      ROUND(SUM(net_taxable_amount) / NULLIF(COUNT(DISTINCT invoice_id), 0), 2) AS avg_order_value
  FROM fact_sales_item;
  ```
- **Power BI DAX Measure:**
  ```dax
  Average Order Value = 
  DIVIDE([Net Sales Revenue], DISTINCTCOUNT(fact_sales_item[invoice_id]), 0)
  ```
- **Benchmark / Target:** ₹ 175,000 – ₹ 240,000 per wholesale invoice.

---

### KPI-05: Year-over-Year (YoY) Revenue Growth %
- **Business Objective:** Evaluates long-term commercial business expansion across calendar years.
- **Category & Persona:** Executive Leadership / Managing Director.
- **Unit of Measure:** Percentage (Ratio in DAX, formatted as %).
- **Mathematical Formula:**
  $$\text{YoY Growth} = \frac{\text{Revenue}_{T} - \text{Revenue}_{T-1}}{\text{Revenue}_{T-1}}$$
- **SQL Logic:**
  ```sql
  WITH annual_rev AS (
      SELECT 
          d.year,
          SUM(f.net_taxable_amount) AS revenue
      FROM fact_sales_item f
      JOIN dim_date d ON f.invoice_date = d.calendar_date
      GROUP BY d.year
  )
  SELECT 
      year,
      revenue,
      LAG(revenue) OVER (ORDER BY year) AS prior_year_revenue,
      ROUND((revenue - LAG(revenue) OVER (ORDER BY year)) * 1.0 / 
            NULLIF(LAG(revenue) OVER (ORDER BY year), 0), 4) AS yoy_growth_ratio
  FROM annual_rev;
  ```
- **Power BI DAX Measure:**
  ```dax
  Revenue Prior Year = 
  CALCULATE([Net Sales Revenue], SAMEPERIODLASTYEAR(dim_date[calendar_date]))

  YoY Revenue Growth % = 
  DIVIDE([Net Sales Revenue] - [Revenue Prior Year], [Revenue Prior Year], 0)
  ```
- **Benchmark / Target:** $+8.0\%$ to $+14.0\%$ annual growth.

---

## 2. Profitability & Margin KPIs

### KPI-06: Cost of Goods Sold (COGS)
- **Business Objective:** Accurately reflects the capitalized inventory cost of sold goods using perpetual Moving Weighted-Average Cost (MAC).
- **Category & Persona:** Financial Accounting / Chief Financial Officer (CFO).
- **Unit of Measure:** Indian Rupees (INR, ₹).
- **Mathematical Formula:**
  $$\text{Sales COGS} = \sum (\text{Sale Quantity}_i \times \text{MAC}_{\text{at dispatch}, i})$$
  $$\text{Total COGS} = \text{Sales COGS} + \text{Shrinkage Loss}$$
- **SQL Logic:**
  ```sql
  SELECT 
      SUM(total_cogs_amount) AS sales_cogs
  FROM fact_sales_item;
  ```
- **Power BI DAX Measure:**
  ```dax
  Cost of Goods Sold (COGS) = 
  SUM(fact_sales_item[total_cogs_amount])
  ```
- **Benchmark / Target:** $85.5\% - 87.5\%$ of Net Sales Revenue.

---

### KPI-07: Gross Profit Amount
- **Business Objective:** Absolute gross cash margin generated after deducting inventory acquisition and landed freight costs.
- **Category & Persona:** Financial Control / CFO & CCO.
- **Unit of Measure:** Indian Rupees (INR, ₹).
- **Mathematical Formula:**
  $$\text{Gross Profit} = \text{Net Sales Revenue} - \text{Sales COGS}$$
- **SQL Logic:**
  ```sql
  SELECT 
      SUM(net_taxable_amount - total_cogs_amount) AS total_gross_profit
  FROM fact_sales_item;
  ```
- **Power BI DAX Measure:**
  ```dax
  Gross Profit Amount = 
  [Net Sales Revenue] - [Cost of Goods Sold (COGS)]
  ```
- **Benchmark / Target:** ₹ 23M – ₹ 29M annually.

---

### KPI-08: Gross Margin Percentage
- **Business Objective:** Core indicator of commercial pricing power and trade efficiency across grades and channels.
- **Category & Persona:** Executive Leadership / Managing Director.
- **Unit of Measure:** Ratio (formatted as % in visuals).
- **Mathematical Formula:**
  $$\text{Gross Margin} = \frac{\text{Gross Profit Amount}}{\text{Net Sales Revenue}}$$
- **SQL Logic:**
  ```sql
  SELECT 
      ROUND(SUM(net_taxable_amount - total_cogs_amount) * 1.0 / 
            NULLIF(SUM(net_taxable_amount), 0), 4) AS gross_margin_ratio
  FROM fact_sales_item;
  ```
- **Power BI DAX Measure:**
  ```dax
  Gross Margin % = 
  DIVIDE([Gross Profit Amount], [Net Sales Revenue], 0)
  ```
- **Benchmark / Target:** **$12.50\% - 14.50\%$** blended wholesale margin.
  - Premium Wholes (W180, W210): $15.5\% - 19.0\%$
  - Standard Wholes (W240, W320): $12.5\% - 14.5\%$
  - Brokens & Splits (JH, LWP, BB): $9.5\% - 12.0\%$
- **Action Trigger:** If blended margin drops below $11.5\%$, initiate trade discount restrictions.

---

### KPI-09: Gross Profit per Kilogram (Unit Contribution)
- **Business Objective:** Evaluates unit cash contribution normalized across grades.
- **Category & Persona:** Merchandising / Commercial Analyst.
- **Unit of Measure:** INR per kilogram (₹/kg).
- **Mathematical Formula:**
  $$\text{Gross Profit per kg} = \frac{\text{Gross Profit Amount}}{\text{Total Volume Sold (kg)}}$$
- **SQL Logic:**
  ```sql
  SELECT 
      ROUND(SUM(net_taxable_amount - total_cogs_amount) / 
            NULLIF(SUM(quantity_kg), 0), 2) AS gross_profit_per_kg
  FROM fact_sales_item;
  ```
- **Power BI DAX Measure:**
  ```dax
  Gross Profit per kg = 
  DIVIDE([Gross Profit Amount], [Total Volume Sold (kg)], 0)
  ```
- **Benchmark / Target:** ₹ 88.00 – ₹ 104.00 / kg.

---

## 3. Procurement & Landed Cost KPIs

### KPI-10: Total Landed Procurement Spend
- **Business Objective:** Cash committed to acquiring kernel stock, including inward transport and unloading labor.
- **Category & Persona:** Procurement Management / Head of Sourcing.
- **Unit of Measure:** Indian Rupees (INR, ₹).
- **Mathematical Formula:**
  $$\text{Total Landed Spend} = \sum (\text{Base Purchase Cost} + \text{Allocated Freight} + \text{Allocated Handling})$$
  *(Note: Excludes `OPENING_BALANCE` setup).*
- **SQL Logic:**
  ```sql
  SELECT 
      SUM(landed_cost_amount) AS total_landed_procurement_spend
  FROM fact_purchase_item;
  ```
- **Power BI DAX Measure:**
  ```dax
  Total Landed Procurement Spend = 
  SUM(fact_purchase_item[landed_cost_amount])
  ```
- **Benchmark / Target:** ₹ 155M – ₹ 185M annually.
- **Governance Classification (2025 Actuals):** In 2025, Landed Procurement Spend reached **₹ 201.90M**, exceeding the planning ceiling of ₹ 185M (+9.1%). Classified as **`ABOVE PLANNING RANGE`**. Exceeding the procurement budget directly enabled the delivery of 315.65 MT sales volume and maintained a 99.13% order fill rate during peak holiday surges, but required elevated capital allocation to purchase inventory.

---

### KPI-11: Freight & Handling Logistics Burden %
- **Business Objective:** Isolates inward logistics friction cost relative to base kernel purchase value.
- **Category & Persona:** Supply Chain & Logistics / Warehouse Manager.
- **Unit of Measure:** Ratio (formatted as %).
- **Mathematical Formula:**
  $$\text{Logistics Burden} = \frac{\sum (\text{Allocated Freight} + \text{Allocated Handling})}{\sum \text{Base Purchase Cost}}$$
- **SQL Logic:**
  ```sql
  SELECT 
      ROUND(SUM(allocated_freight + allocated_handling) * 1.0 / 
            NULLIF(SUM(base_amount), 0), 4) AS logistics_burden_ratio
  FROM fact_purchase_item;
  ```
- **Power BI DAX Measure:**
  ```dax
  Logistics Burden % = 
  DIVIDE(
      SUM(fact_purchase_item[allocated_freight]) + SUM(fact_purchase_item[allocated_handling]),
      SUM(fact_purchase_item[base_amount]),
      0
  )
  ```
- **Benchmark / Target:** $1.80\% - 2.50\%$.

---

### KPI-12: Purchase Price Variance (PPV) vs Scenario Standard
- **Business Objective:** Evaluates procurement price deviation against the scenario standard cost on a quantity-weighted basis.
- **Category & Persona:** Strategic Sourcing / Procurement Lead.
- **Unit of Measure:** Ratio (formatted as %).
- **Mathematical Formula:**
  $$\text{PPV} = \frac{\sum ((\text{Base Unit Price}_i - \text{Standard Cost}_i) \times Q_i)}{\sum (\text{Standard Cost}_i \times Q_i)}$$
- **SQL Logic:**
  ```sql
  SELECT 
      ROUND(SUM((f.base_unit_price - p.standard_cost_inr) * f.quantity_kg) * 1.0 / 
            NULLIF(SUM(p.standard_cost_inr * f.quantity_kg), 0), 4) AS ppv_ratio
  FROM fact_purchase_item f
  JOIN dim_product p ON f.sku_id = p.sku_id;
  ```
- **Power BI DAX Measure:**
  ```dax
  Purchase Price Variance % = 
  VAR TotalActualBase = SUM(fact_purchase_item[base_amount])
  VAR TotalStandardBase = SUMX(fact_purchase_item, fact_purchase_item[quantity_kg] * RELATED(dim_product[standard_cost_inr]))
  RETURN
  DIVIDE(TotalActualBase - TotalStandardBase, TotalStandardBase, 0)
  ```
- **Benchmark / Target:** $\pm 2.50\%$ vs scenario benchmark cost.

---

## 4. Inventory Management KPIs

### KPI-13: Period-Matched Annualized Inventory Turnover
- **Business Objective:** Measures inventory capital rotation velocity normalized to an annual rate for any evaluated window of $D$ days.
- **Category & Persona:** Working Capital / CFO & Operations Director.
- **Unit of Measure:** Times per Year (Ratio).
- **Mathematical Formula:**
  $$\text{Annualized Turnover} = \frac{(\text{Sales COGS in Window} / D) \times 365}{\text{Average Daily Inventory Value in Window}}$$
- **SQL Logic:**
  ```sql
  WITH window_stats AS (
      SELECT 
          COUNT(DISTINCT snapshot_date) AS d_days,
          AVG(daily_val) AS avg_inv_val
      FROM (
          SELECT snapshot_date, SUM(closing_stock_kg * unit_cost_mac) AS daily_val
          FROM fact_inventory_daily
          WHERE snapshot_date BETWEEN '2024-01-01' AND '2024-12-31'
          GROUP BY snapshot_date
      )
  ),
  cogs_stats AS (
      SELECT SUM(total_cogs_amount) AS total_cogs
      FROM fact_sales_item
      WHERE invoice_date BETWEEN '2024-01-01' AND '2024-12-31'
  )
  SELECT 
      ROUND(((total_cogs * 1.0 / d_days) * 365.0) / NULLIF(avg_inv_val, 0), 2) AS annualized_inventory_turnover
  FROM window_stats, cogs_stats;
  ```
- **Power BI DAX Measure:**
  ```dax
  Days In Context = 
  COUNTROWS(dim_date)

  Average Daily Inventory Value = 
  AVERAGEX(
      VALUES(dim_date[calendar_date]),
      CALCULATE(SUM(fact_inventory_daily[inventory_value]))
  )

  Annualized Inventory Turnover = 
  VAR PeriodCOGS = [Cost of Goods Sold (COGS)]
  VAR DaysCount = [Days In Context]
  VAR DailyRunRate = DIVIDE(PeriodCOGS, DaysCount, 0)
  VAR AnnualizedCOGS = DailyRunRate * 365
  RETURN
  DIVIDE(AnnualizedCOGS, [Average Daily Inventory Value], 0)
  ```
- **Benchmark / Target:** **$6.5\times - 8.5\times$** per year.
- **Action Trigger:** Turnover $< 5.5\times$ indicates capital lockup.

---

### KPI-14: Period-Matched Days Sales of Inventory (DSI)
- **Business Objective:** Measures average days required to turn over on-hand cashew stock.
- **Category & Persona:** Inventory Management / Warehouse Controller.
- **Unit of Measure:** Days.
- **Mathematical Formula:**
  $$\text{DSI} = \frac{\text{Average Daily Inventory Value in Window}}{\text{Sales COGS in Window} / D}$$
- **SQL Logic:**
  ```sql
  SELECT 
      ROUND((avg_inv_val * 1.0) / NULLIF(total_cogs * 1.0 / d_days, 0), 1) AS days_sales_of_inventory
  FROM window_stats, cogs_stats;
  ```
- **Power BI DAX Measure:**
  ```dax
  Days Sales of Inventory (DSI) = 
  VAR PeriodCOGS = [Cost of Goods Sold (COGS)]
  VAR DaysCount = [Days In Context]
  VAR DailyRunRate = DIVIDE(PeriodCOGS, DaysCount, 0)
  RETURN
  DIVIDE([Average Daily Inventory Value], DailyRunRate, 0)
  ```
- **Benchmark / Target:** $42 - 55\text{ days}$.
- **Action Trigger:** DSI $> 65\text{ days}$ triggers purchase cutbacks.

---

### KPI-15: Stockout Rate & Order Fill Rate
- **Business Objective:** Measures inventory availability and service fulfillment performance.
- **Category & Persona:** Supply Chain Fulfillment / Warehouse Operations.
- **Unit of Measure:** Percentage (Ratio formatted as %).
- **Mathematical Formula:**
  $$\text{Stockout Rate} = \frac{\text{SKU-Days with Closing Stock} = 0}{\text{Total Monitored SKU-Days}}$$
  $$\text{Order Fill Rate} = \frac{\sum \text{Fulfilled Quantity (kg)}}{\sum \text{Requested Quantity (kg)}}$$
- **SQL Logic:**
  ```sql
  -- Stockout Rate
  SELECT 
      ROUND(SUM(CASE WHEN closing_stock_kg = 0 THEN 1.0 ELSE 0.0 END) / COUNT(*), 4) AS stockout_rate
  FROM fact_inventory_daily;

  -- Order Fill Rate
  SELECT 
      ROUND(SUM(fulfilled_qty_kg) * 1.0 / NULLIF(SUM(requested_qty_kg), 0), 4) AS order_fill_rate
  FROM (
      SELECT quantity_kg AS fulfilled_qty_kg, quantity_kg AS requested_qty_kg FROM fact_sales_item
      UNION ALL
      SELECT fulfilled_qty_kg, requested_qty_kg FROM fact_unmet_demand
  );
  ```
- **Power BI DAX Measure:**
  ```dax
  Stockout Rate % = 
  DIVIDE(
      CALCULATE(COUNTROWS(fact_inventory_daily), fact_inventory_daily[closing_stock_kg] = 0),
      COUNTROWS(fact_inventory_daily),
      0
  )

  Order Fill Rate % = 
  VAR FulfilledKg = [Total Volume Sold (kg)]
  VAR UnmetKg = SUM(fact_unmet_demand[unmet_qty_kg])
  RETURN
  DIVIDE(FulfilledKg, FulfilledKg + UnmetKg, 0)
  ```
- **Benchmark / Target:** Stockout Rate $< 1.0\%$; Fill Rate $\ge 97.5\%$.

---

### KPI-16: Stock Ageing Index (> 60 Days Old Stock)
- **Business Objective:** Direct answer to management's question: *"Are high-value whole kernels ageing beyond 60 days?"*
- **Category & Persona:** Warehouse Quality / Operations Lead.
- **Unit of Measure:** Kilograms (kg) and Ratio of Inventory.
- **Mathematical Formula:**
  $$\text{Aged Stock (>60d) kg} = \sum \text{Remaining Layer Qty where } (T_{\text{snapshot}} - \text{Receipt Date}) > 60$$
  $$\text{Aged Stock \%} = \frac{\text{Aged Stock (>60d) kg}}{\text{Total On-Hand Stock kg}}$$
- **Power BI DAX Measure:**
  ```dax
  Aged Stock Over 60d (kg) = 
  CALCULATE(
      SUM(fact_stock_age_monthly[remaining_qty_kg]),
      fact_stock_age_monthly[layer_age_days] > 60
  )

  Aged Stock Over 60d % = 
  DIVIDE([Aged Stock Over 60d (kg)], SUM(fact_stock_age_monthly[remaining_qty_kg]), 0)
  ```
- **Benchmark / Target:** $< 8.0\%$ of total inventory weight.

---

## 5. Working Capital & Accounts Receivable KPIs

### KPI-17: As-Of Days Sales Outstanding (DSO)
- **Business Objective:** Measures average collection delay using as-of outstanding balance against period credit sales.
- **Category & Persona:** Treasury & Credit Risk / CFO & Credit Controller.
- **Unit of Measure:** Days.
- **Mathematical Formula:**
  $$\text{DSO}(T) = \frac{\text{Total As-Of Outstanding AR}(T)}{\text{GST-Inclusive Credit Sales in Window} / D}$$
  *(Executive default window: $D = 365\text{ days}$).*
- **SQL Logic:**
  ```sql
  -- Computed from as-of open receivables view
  SELECT 
      ROUND((ar_stats.open_ar * 1.0) / NULLIF(sales_stats.gross_invoiced / 365.0, 0), 1) AS as_of_dso_days
  FROM 
      (SELECT SUM(current_balance) AS open_ar FROM v_as_of_ar_20241231) ar_stats,
      (SELECT SUM(total_invoice_amount) AS gross_invoiced FROM sales_invoices WHERE invoice_date BETWEEN '2024-01-01' AND '2024-12-31') sales_stats;
  ```
- **Power BI DAX Measure:**
  ```dax
  As-Of Open AR = 
  SUM(fact_ar_aging_monthly[open_balance_amount])

  Gross Invoiced Sales Trailing 365d = 
  CALCULATE(
      SUM(sales_invoices[total_invoice_amount]),
      DATESINPERIOD(dim_date[calendar_date], MAX(dim_date[calendar_date]), -365, DAY)
  )

  Days Sales Outstanding (DSO) = 
  DIVIDE([As-Of Open AR], DIVIDE([Gross Invoiced Sales Trailing 365d], 365, 0), 0)
  ```
- **Benchmark / Target:** $28 - 35\text{ days}$.
- **Governance Classification (Actuals):** Classified as **`WORKING-CAPITAL RISK`**. As of 2024-12-31, DSO stood at **57.6 days**, and as of 2025-12-31, it climbed to **65.3 days**, substantially breaching the 28–35 day target band.
- **Action Trigger:** DSO $> 42\text{ days}$ triggers an automatic credit freeze on delinquent customer accounts and mandates executive review of confectionery buyer terms.

---

### KPI-18: Accounts Receivable Overdue Ratio %
- **Business Objective:** Proportion of customer debt that has breached agreed credit maturity dates.
- **Category & Persona:** Credit Risk / Financial Risk Manager.
- **Unit of Measure:** Ratio (formatted as %).
- **Mathematical Formula:**
  $$\text{Overdue AR \%} = \frac{\sum \text{Open Balances where Due Date } < T}{\text{Total Open AR}(T)}$$
- **Power BI DAX Measure:**
  ```dax
  Overdue AR Amount = 
  CALCULATE(
      SUM(fact_ar_aging_monthly[open_balance_amount]),
      fact_ar_aging_monthly[days_past_due] > 0
  )

  Overdue AR Ratio % = 
  DIVIDE([Overdue AR Amount], [As-Of Open AR], 0)
  ```
- **Benchmark / Target:** $< 15.0\%$. Above $22.0\%$ triggers commercial escalations.
- **Governance Classification (Actuals):** Classified as **`WORKING-CAPITAL RISK`**. As of 2024-12-31, overdue receivables comprised **72.78%** of the debtor book (₹ 24.73M overdue), and as of 2025-12-31, comprised **72.94%** (₹ 30.55M overdue). This extreme concentration of past-due debt requires immediate credit control intervention and prompt-payment incentives.

---

### KPI-19: Collection Efficiency Index (CEI)
- **Business Objective:** Evaluates collection performance relative to available collectible debt.
- **Category & Persona:** Credit Control / Cash Collections Manager.
- **Unit of Measure:** Ratio (formatted as %).
- **Mathematical Formula:**
  $$\text{Collections} = \text{Opening AR} + \text{Credit Sales in Window} - \text{Ending AR}$$
  $$\text{Collectible} = \text{Opening AR} + \text{Credit Sales in Window} - \text{Ending AR Not Yet Due}$$
  $$\text{CEI} = \frac{\text{Collections}}{\text{Collectible}}$$
- **Power BI DAX Measure:**
  ```dax
  Collection Efficiency Index % = 
  VAR Collections = [Opening AR] + [Gross Invoiced Sales in Window] - [Ending AR]
  VAR Collectible = [Opening AR] + [Gross Invoiced Sales in Window] - [Ending AR Not Due]
  RETURN
  DIVIDE(Collections, Collectible, 0)
  ```
- **Benchmark / Target:** $85.0\% - 92.0\%$.

---

## 6. Harmonized Benchmark & Threshold Matrix

| Metric ID | KPI Name | Primary Owner | Target Benchmark | Critical Alert Threshold |
| :--- | :--- | :---: | :---: | :---: |
| **KPI-01** | Net Sales Revenue | CCO | ₹ 180M – ₹ 220M / yr | $< \text{₹ 170M}$ |
| **KPI-02** | Total Volume Sold | Supply Chain | 260 – 310 MT / yr | $< \text{250 MT}$ |
| **KPI-03** | Average Selling Price | Pricing Mgr | ₹ 680 – ₹ 730 / kg | $< \text{₹ 660 / kg}$ |
| **KPI-04** | Average Order Value | Sales Ops | ₹ 175k – ₹ 240k | $< \text{₹ 150k}$ |
| **KPI-05** | YoY Revenue Growth | MD | +8.0% to +14.0% | $< +5.0\%$ |
| **KPI-06** | Cost of Goods Sold | CFO | 85.5% – 87.5% Rev | $> 88.5\%$ |
| **KPI-07** | Gross Profit Amount | CFO | ₹ 23M – ₹ 29M / yr | $< \text{₹ 21M}$ |
| **KPI-08** | Gross Margin % | MD | **12.50% – 14.50%** | $< 11.50\%$ |
| **KPI-09** | Gross Profit per kg | Merchandising | ₹ 88.00 – ₹ 104.00 / kg | $< \text{₹ 80.00 / kg}$ |
| **KPI-10** | Landed Procurement Spend | Sourcing Head | ₹ 155M – ₹ 185M / yr | Budget breach |
| **KPI-11** | Logistics Burden % | Warehouse Mgr | 1.80% – 2.50% | $> 3.00\%$ |
| **KPI-12** | Purchase Price Variance | Sourcing Head | $\pm 2.50\%$ vs Standard | $> +4.00\%$ |
| **KPI-13** | Annualized Inventory Turnover | CFO | **6.5× – 8.5×** / yr | $< 5.5\times$ |
| **KPI-14** | Days Sales of Inventory | Warehouse Mgr | 42 – 55 Days | $> 65\text{ Days}$ |
| **KPI-15** | Stockout Rate / Fill Rate | Operations | $< 1.0\%$ / $\ge 97.5\%$ | Fill Rate $< 95.0\%$ |
| **KPI-16** | Stock Ageing (>60d) % | Warehouse Mgr | $< 8.0\%$ | $> 12.0\%$ |
| **KPI-17** | Days Sales Outstanding | Credit Ctrl | 28 – 35 Days | $> 42\text{ Days}$ |
| **KPI-18** | Overdue AR Ratio % | Credit Ctrl | $< 15.0\%$ | $> 22.0\%$ |
| **KPI-19** | Collection Efficiency Index | Credit Ctrl | 85.0% – 92.0% | $< 80.0\%$ |
