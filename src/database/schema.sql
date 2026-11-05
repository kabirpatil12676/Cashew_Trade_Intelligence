-- SQLite Relational Database DDL for Konkan Kernel Traders
-- Cashew Trade Intelligence - Analytical Database Schema

PRAGMA foreign_keys = ON;

-- 1. Geography Master
DROP TABLE IF EXISTS geography;
CREATE TABLE geography (
    city_id VARCHAR(10) PRIMARY KEY,
    city_name VARCHAR(50) NOT NULL UNIQUE,
    district VARCHAR(50) NOT NULL,
    state VARCHAR(40) NOT NULL,
    state_code VARCHAR(2) NOT NULL,
    region VARCHAR(30) NOT NULL,
    distance_from_hub_km INTEGER NOT NULL CHECK (distance_from_hub_km >= 0),
    logistics_tier VARCHAR(30) NOT NULL
);

-- 2. Products Master
DROP TABLE IF EXISTS products;
CREATE TABLE products (
    sku_id VARCHAR(20) PRIMARY KEY,
    sku_code VARCHAR(15) NOT NULL UNIQUE,
    product_name VARCHAR(100) NOT NULL,
    grade_code VARCHAR(15) NOT NULL,
    grade_category VARCHAR(30) NOT NULL,
    kernel_type VARCHAR(20) NOT NULL,
    count_per_pound_min INTEGER,
    count_per_pound_max INTEGER,
    packaging_type VARCHAR(30) NOT NULL,
    unit_weight_kg DECIMAL(6,2) NOT NULL CHECK (unit_weight_kg > 0),
    standard_cost_inr DECIMAL(10,2) NOT NULL CHECK (standard_cost_inr > 0),
    base_list_price_inr DECIMAL(10,2) NOT NULL CHECK (base_list_price_inr > 0),
    target_margin_pct DECIMAL(5,2) NOT NULL,
    gst_rate_pct DECIMAL(4,2) NOT NULL,
    hsn_code VARCHAR(10) NOT NULL,
    reorder_level_kg DECIMAL(10,2) NOT NULL CHECK (reorder_level_kg > 0),
    safety_stock_kg DECIMAL(10,2) NOT NULL CHECK (safety_stock_kg > 0),
    is_active BOOLEAN NOT NULL DEFAULT 1
);

-- 3. Suppliers Master
DROP TABLE IF EXISTS suppliers;
CREATE TABLE suppliers (
    supplier_id VARCHAR(15) PRIMARY KEY,
    supplier_name VARCHAR(120) NOT NULL,
    supplier_type VARCHAR(40) NOT NULL,
    contact_person VARCHAR(80),
    phone_number VARCHAR(20),
    email VARCHAR(100),
    city VARCHAR(50) NOT NULL,
    state VARCHAR(40) NOT NULL,
    state_code VARCHAR(2) NOT NULL,
    city_id VARCHAR(10) NOT NULL,
    gstin VARCHAR(15) NOT NULL,
    lead_time_days INTEGER NOT NULL CHECK (lead_time_days > 0),
    payment_terms_days INTEGER NOT NULL CHECK (payment_terms_days >= 0),
    quality_rating DECIMAL(3,2) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    FOREIGN KEY (city_id) REFERENCES geography(city_id)
);

-- 4. Customers Master
DROP TABLE IF EXISTS customers;
CREATE TABLE customers (
    customer_id VARCHAR(15) PRIMARY KEY,
    customer_name VARCHAR(120) NOT NULL,
    trade_name VARCHAR(120) NOT NULL,
    customer_channel VARCHAR(40) NOT NULL,
    customer_tier VARCHAR(10) NOT NULL,
    contact_person VARCHAR(80),
    phone_number VARCHAR(20),
    email VARCHAR(100),
    city VARCHAR(50) NOT NULL,
    state VARCHAR(40) NOT NULL,
    state_code VARCHAR(2) NOT NULL,
    city_id VARCHAR(10) NOT NULL,
    pincode VARCHAR(10) NOT NULL,
    gstin VARCHAR(15) NOT NULL,
    credit_limit_inr DECIMAL(12,2) NOT NULL CHECK (credit_limit_inr >= 0),
    credit_terms_days INTEGER NOT NULL CHECK (credit_terms_days >= 0),
    phone_missing_flag BOOLEAN NOT NULL DEFAULT 0,
    email_missing_flag BOOLEAN NOT NULL DEFAULT 0,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    FOREIGN KEY (city_id) REFERENCES geography(city_id)
);

-- 5. Date Dimension
DROP TABLE IF EXISTS dim_date;
CREATE TABLE dim_date (
    date_key INTEGER PRIMARY KEY,
    calendar_date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    quarter_name VARCHAR(6) NOT NULL,
    year_quarter VARCHAR(8) NOT NULL,
    month_number INTEGER NOT NULL,
    month_name VARCHAR(15) NOT NULL,
    month_year VARCHAR(8) NOT NULL,
    day_of_month INTEGER NOT NULL,
    day_of_week_number INTEGER NOT NULL,
    day_name VARCHAR(10) NOT NULL,
    is_weekend BOOLEAN NOT NULL,
    fiscal_year VARCHAR(8) NOT NULL,
    fiscal_quarter VARCHAR(6) NOT NULL,
    fiscal_month_number INTEGER NOT NULL,
    trading_season VARCHAR(35) NOT NULL,
    is_festive_peak BOOLEAN NOT NULL
);

-- 6. Purchase Receipts Header
DROP TABLE IF EXISTS purchase_receipts;
CREATE TABLE purchase_receipts (
    receipt_id VARCHAR(20) PRIMARY KEY,
    po_number VARCHAR(20) NOT NULL,
    supplier_id VARCHAR(15) NOT NULL,
    order_date DATE NOT NULL,
    receipt_date DATE NOT NULL,
    supplier_invoice_no VARCHAR(30) NOT NULL,
    total_quantity_kg DECIMAL(10,2) NOT NULL CHECK (total_quantity_kg > 0),
    subtotal_amount DECIMAL(12,2) NOT NULL CHECK (subtotal_amount > 0),
    freight_charges DECIMAL(10,2) NOT NULL CHECK (freight_charges >= 0),
    handling_charges DECIMAL(8,2) NOT NULL CHECK (handling_charges >= 0),
    gst_amount DECIMAL(10,2) NOT NULL CHECK (gst_amount >= 0),
    total_receipt_amount DECIMAL(12,2) NOT NULL CHECK (total_receipt_amount > 0),
    payment_status VARCHAR(20) NOT NULL,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
);

-- 7. Purchase Receipt Items
DROP TABLE IF EXISTS purchase_receipt_items;
CREATE TABLE purchase_receipt_items (
    receipt_item_id VARCHAR(25) PRIMARY KEY,
    receipt_id VARCHAR(20) NOT NULL,
    sku_id VARCHAR(20) NOT NULL,
    quantity_kg DECIMAL(10,2) NOT NULL CHECK (quantity_kg > 0),
    base_unit_price DECIMAL(10,2) NOT NULL CHECK (base_unit_price > 0),
    base_amount DECIMAL(12,2) NOT NULL,
    allocated_freight DECIMAL(10,2) NOT NULL CHECK (allocated_freight >= 0),
    allocated_handling DECIMAL(8,2) NOT NULL CHECK (allocated_handling >= 0),
    landed_cost_amount DECIMAL(12,2) NOT NULL,
    landed_unit_cost DECIMAL(10,4) NOT NULL,
    gst_rate_pct DECIMAL(4,2) NOT NULL,
    gst_amount DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (receipt_id) REFERENCES purchase_receipts(receipt_id),
    FOREIGN KEY (sku_id) REFERENCES products(sku_id)
);

-- 8. Sales Invoices Header
DROP TABLE IF EXISTS sales_invoices;
CREATE TABLE sales_invoices (
    invoice_id VARCHAR(20) PRIMARY KEY,
    invoice_number VARCHAR(25) NOT NULL UNIQUE,
    customer_id VARCHAR(15) NOT NULL,
    invoice_date DATE NOT NULL,
    due_date DATE NOT NULL,
    payment_terms_days INTEGER NOT NULL,
    total_quantity_kg DECIMAL(10,2) NOT NULL CHECK (total_quantity_kg > 0),
    gross_subtotal DECIMAL(12,2) NOT NULL CHECK (gross_subtotal > 0),
    discount_amount DECIMAL(10,2) NOT NULL CHECK (discount_amount >= 0),
    net_taxable_amount DECIMAL(12,2) NOT NULL CHECK (net_taxable_amount > 0),
    cgst_amount DECIMAL(10,2) NOT NULL CHECK (cgst_amount >= 0),
    sgst_amount DECIMAL(10,2) NOT NULL CHECK (sgst_amount >= 0),
    igst_amount DECIMAL(10,2) NOT NULL CHECK (igst_amount >= 0),
    total_gst_amount DECIMAL(10,2) NOT NULL CHECK (total_gst_amount >= 0),
    total_invoice_amount DECIMAL(12,2) NOT NULL CHECK (total_invoice_amount > 0),
    current_paid_amount DECIMAL(12,2) NOT NULL DEFAULT 0.0,
    current_balance_amount DECIMAL(12,2) NOT NULL DEFAULT 0.0,
    current_payment_status VARCHAR(20) NOT NULL DEFAULT 'Unpaid',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- 9. Sales Invoice Items
DROP TABLE IF EXISTS sales_invoice_items;
CREATE TABLE sales_invoice_items (
    invoice_item_id VARCHAR(25) PRIMARY KEY,
    invoice_id VARCHAR(20) NOT NULL,
    sku_id VARCHAR(20) NOT NULL,
    quantity_kg DECIMAL(10,2) NOT NULL CHECK (quantity_kg > 0),
    unit_list_price DECIMAL(10,2) NOT NULL CHECK (unit_list_price > 0),
    gross_amount DECIMAL(12,2) NOT NULL,
    discount_pct DECIMAL(4,2) NOT NULL CHECK (discount_pct >= 0 AND discount_pct <= 7.00),
    discount_amount DECIMAL(10,2) NOT NULL CHECK (discount_amount >= 0),
    net_taxable_amount DECIMAL(12,2) NOT NULL,
    unit_cost_mac DECIMAL(10,4) NOT NULL CHECK (unit_cost_mac > 0),
    total_cogs_amount DECIMAL(12,2) NOT NULL,
    line_gross_profit DECIMAL(12,2) NOT NULL,
    gst_rate_pct DECIMAL(4,2) NOT NULL,
    gst_amount DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (invoice_id) REFERENCES sales_invoices(invoice_id),
    FOREIGN KEY (sku_id) REFERENCES products(sku_id)
);

-- 10. Customer Cash Remittances
DROP TABLE IF EXISTS customer_payments;
CREATE TABLE customer_payments (
    payment_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(15) NOT NULL,
    payment_date DATE NOT NULL,
    payment_amount DECIMAL(12,2) NOT NULL CHECK (payment_amount > 0),
    payment_mode VARCHAR(20) NOT NULL,
    reference_number VARCHAR(40) NOT NULL,
    unallocated_amount DECIMAL(10,2) NOT NULL DEFAULT 0.0,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- 11. Payment Allocations (FIFO Settlement Bridge)
DROP TABLE IF EXISTS payment_allocations;
CREATE TABLE payment_allocations (
    allocation_id VARCHAR(25) PRIMARY KEY,
    payment_id VARCHAR(20) NOT NULL,
    invoice_id VARCHAR(20) NOT NULL,
    customer_id VARCHAR(15) NOT NULL,
    allocation_date DATE NOT NULL,
    allocated_amount DECIMAL(12,2) NOT NULL CHECK (allocated_amount > 0),
    UNIQUE(payment_id, invoice_id),
    FOREIGN KEY (payment_id) REFERENCES customer_payments(payment_id),
    FOREIGN KEY (invoice_id) REFERENCES sales_invoices(invoice_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- 12. Perpetual Inventory Movement Ledger
DROP TABLE IF EXISTS inventory_ledger;
CREATE TABLE inventory_ledger (
    entry_id VARCHAR(25) PRIMARY KEY,
    sequence_no INTEGER NOT NULL UNIQUE,
    transaction_timestamp DATETIME NOT NULL,
    transaction_type VARCHAR(25) NOT NULL,
    reference_type VARCHAR(20) NOT NULL,
    reference_id VARCHAR(25) NOT NULL,
    reference_item_id VARCHAR(25),
    sku_id VARCHAR(20) NOT NULL,
    quantity_in_kg DECIMAL(10,2) NOT NULL CHECK (quantity_in_kg >= 0),
    quantity_out_kg DECIMAL(10,2) NOT NULL CHECK (quantity_out_kg >= 0),
    balance_qty_kg DECIMAL(10,2) NOT NULL CHECK (balance_qty_kg >= 0),
    transaction_unit_cost DECIMAL(10,4) NOT NULL CHECK (transaction_unit_cost >= 0),
    inventory_value DECIMAL(14,2) NOT NULL CHECK (inventory_value >= 0),
    moving_avg_cost DECIMAL(10,4) NOT NULL CHECK (moving_avg_cost >= 0),
    FOREIGN KEY (sku_id) REFERENCES products(sku_id)
);

-- 13. FIFO Physical Batch Layers (Stock Ageing)
DROP TABLE IF EXISTS inventory_layers;
CREATE TABLE inventory_layers (
    layer_id VARCHAR(25) PRIMARY KEY,
    receipt_id VARCHAR(20) NOT NULL,
    receipt_date DATE NOT NULL,
    supplier_id VARCHAR(15) NOT NULL,
    sku_id VARCHAR(20) NOT NULL,
    initial_qty_kg DECIMAL(10,2) NOT NULL CHECK (initial_qty_kg > 0),
    remaining_qty_kg DECIMAL(10,2) NOT NULL CHECK (remaining_qty_kg >= 0),
    landed_unit_cost DECIMAL(10,4) NOT NULL CHECK (landed_unit_cost > 0),
    is_depleted BOOLEAN NOT NULL DEFAULT 0,
    FOREIGN KEY (sku_id) REFERENCES products(sku_id),
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
);

-- 14. Unfulfilled Customer Demand (Lost Sales Tracking)
DROP TABLE IF EXISTS unfulfilled_orders;
CREATE TABLE unfulfilled_orders (
    unmet_id VARCHAR(25) PRIMARY KEY,
    order_date DATE NOT NULL,
    customer_id VARCHAR(15) NOT NULL,
    sku_id VARCHAR(20) NOT NULL,
    requested_qty_kg DECIMAL(10,2) NOT NULL CHECK (requested_qty_kg > 0),
    fulfilled_qty_kg DECIMAL(10,2) NOT NULL CHECK (fulfilled_qty_kg >= 0),
    unmet_qty_kg DECIMAL(10,2) NOT NULL CHECK (unmet_qty_kg > 0),
    reason_code VARCHAR(30) NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (sku_id) REFERENCES products(sku_id)
);

-- 15. Daily Inventory Snapshot
DROP TABLE IF EXISTS fact_inventory_daily;
CREATE TABLE fact_inventory_daily (
    snapshot_id VARCHAR(35) PRIMARY KEY,
    date_key INTEGER NOT NULL,
    snapshot_date DATE NOT NULL,
    sku_id VARCHAR(20) NOT NULL,
    closing_stock_kg DECIMAL(10,2) NOT NULL CHECK (closing_stock_kg >= 0),
    unit_cost_mac DECIMAL(10,4) NOT NULL CHECK (unit_cost_mac > 0),
    inventory_value DECIMAL(14,2) NOT NULL CHECK (inventory_value >= 0),
    reorder_level_kg DECIMAL(10,2) NOT NULL,
    safety_stock_kg DECIMAL(10,2) NOT NULL,
    stockout_flag BOOLEAN NOT NULL,
    under_reorder_flag BOOLEAN NOT NULL,
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY (sku_id) REFERENCES products(sku_id)
);

-- Performance Indexes
CREATE INDEX IF NOT EXISTS idx_sales_inv_cust ON sales_invoices(customer_id);
CREATE INDEX IF NOT EXISTS idx_sales_inv_date ON sales_invoices(invoice_date);
CREATE INDEX IF NOT EXISTS idx_sales_items_inv ON sales_invoice_items(invoice_id);
CREATE INDEX IF NOT EXISTS idx_sales_items_sku ON sales_invoice_items(sku_id);
CREATE INDEX IF NOT EXISTS idx_purch_rec_supp ON purchase_receipts(supplier_id);
CREATE INDEX IF NOT EXISTS idx_purch_items_rec ON purchase_receipt_items(receipt_id);
CREATE INDEX IF NOT EXISTS idx_purch_items_sku ON purchase_receipt_items(sku_id);
CREATE INDEX IF NOT EXISTS idx_alloc_inv ON payment_allocations(invoice_id);
CREATE INDEX IF NOT EXISTS idx_alloc_cust ON payment_allocations(customer_id);
CREATE INDEX IF NOT EXISTS idx_ledger_sku_seq ON inventory_ledger(sku_id, sequence_no);
CREATE INDEX IF NOT EXISTS idx_layers_sku_dep ON inventory_layers(sku_id, is_depleted);
CREATE INDEX IF NOT EXISTS idx_inv_daily_date ON fact_inventory_daily(snapshot_date);

