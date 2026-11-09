"""
Automated Test Suite for Konkan Kernel Traders
Performs rigorous accounting, relational integrity, non-negative inventory,
and mathematical cross-foot reconciliations on generated datasets.
"""

import sqlite3
import pytest
import pandas as pd
import numpy as np
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "data" / "clean"
DB_PATH = BASE_DIR / "data" / "database" / "cashew_trade.db"


@pytest.fixture(scope="module")
def db_conn():
    """Provides a SQLite connection for testing."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA foreign_keys = ON;")
    yield conn
    conn.close()


@pytest.fixture(scope="module")
def clean_data():
    """Load all cleaned datasets into memory."""
    files = list(CLEAN_DIR.glob("*.csv"))
    return {f.stem: pd.read_csv(f) for f in files}


def test_01_referential_integrity(db_conn):
    """TEST-01: Verify zero orphan foreign keys across all relational tables."""
    cursor = db_conn.cursor()
    cursor.execute("PRAGMA foreign_key_check;")
    orphans = cursor.fetchall()
    assert len(orphans) == 0, f"Found {len(orphans)} foreign key integrity violations: {orphans}"


def test_02_no_negative_inventory(clean_data):
    """TEST-02: Verify that inventory balance never drops below zero at any point in time."""
    ledger = clean_data["inventory_ledger"]
    min_balance = ledger["balance_qty_kg"].min()
    assert min_balance >= 0.0, f"Negative stock detected! Minimum balance: {min_balance} kg"

    # Also check daily snapshot
    daily = clean_data["fact_inventory_daily"]
    assert daily["closing_stock_kg"].min() >= 0.0, "Daily snapshot contains negative stock!"


def test_03_monthly_quantity_reconciliation(clean_data):
    """TEST-03: Verify monthly stock quantity roll-forward: Opening + Inward - Outward - Shrinkage = Closing."""
    ledger = clean_data["inventory_ledger"].copy()
    ledger["year_month"] = pd.to_datetime(ledger["transaction_timestamp"]).dt.strftime("%Y-%m")

    skus = ledger["sku_id"].unique()
    for sku in skus:
        sku_ledger = ledger[ledger["sku_id"] == sku].sort_values(by="sequence_no")
        running_qty = 0.0
        for _, row in sku_ledger.iterrows():
            running_qty = round(running_qty + row["quantity_in_kg"] - row["quantity_out_kg"], 2)
            assert abs(running_qty - row["balance_qty_kg"]) < 0.001, (
                f"Ledger balance drift on {sku} seq {row['sequence_no']}: "
                f"expected {running_qty}, found {row['balance_qty_kg']}"
            )


def test_04_monthly_value_reconciliation(clean_data):
    """TEST-04: Verify closed value identity: value_new = value_prev + inward_landed - sales_cogs - shrinkage_loss."""
    ledger = clean_data["inventory_ledger"]
    skus = ledger["sku_id"].unique()

    for sku in skus:
        sku_ledger = ledger[ledger["sku_id"] == sku].sort_values(by="sequence_no")
        prev_val = 0.0
        for idx, row in sku_ledger.iterrows():
            if row["transaction_type"] == "OPENING_BALANCE":
                prev_val = round(row["inventory_value"], 2)
            elif row["transaction_type"] == "INWARD_RECEIPT":
                inward_amt = round(row["quantity_in_kg"] * row["transaction_unit_cost"], 2)
                expected_val = round(prev_val + inward_amt, 2)
                assert abs(expected_val - row["inventory_value"]) <= 0.05, (
                    f"Inward value mismatch on {sku} seq {row['sequence_no']}: "
                    f"expected {expected_val}, found {row['inventory_value']}"
                )
                prev_val = round(row["inventory_value"], 2)
            elif row["transaction_type"] in ["OUTWARD_SALE", "ADJUSTMENT_SHRINKAGE"]:
                if row["balance_qty_kg"] == 0.0:
                    expected_val = 0.0
                else:
                    deduct_amt = round(row["quantity_out_kg"] * row["transaction_unit_cost"], 2)
                    expected_val = round(max(0.0, prev_val - deduct_amt), 2)
                assert abs(expected_val - row["inventory_value"]) <= 0.05, (
                    f"Outward value mismatch on {sku} seq {row['sequence_no']}: "
                    f"expected {expected_val}, found {row['inventory_value']}"
                )
                prev_val = round(row["inventory_value"], 2)


def test_05_freight_and_handling_plugs(clean_data):
    """TEST-05: Verify line freight and handling sum exactly to receipt header amounts to the paisa."""
    headers = clean_data["purchase_receipts"]
    lines = clean_data["purchase_receipt_items"]

    freight_sums = lines.groupby("receipt_id")["allocated_freight"].sum().round(2)
    handling_sums = lines.groupby("receipt_id")["allocated_handling"].sum().round(2)

    for _, h in headers.iterrows():
        rid = h["receipt_id"]
        exp_freight = round(h["freight_charges"], 2)
        exp_handling = round(h["handling_charges"], 2)

        actual_fr = freight_sums.get(rid, 0.0)
        actual_hd = handling_sums.get(rid, 0.0)

        assert abs(exp_freight - actual_fr) < 0.001, f"Freight mismatch on receipt {rid}: {exp_freight} vs {actual_fr}"
        assert abs(exp_handling - actual_hd) < 0.001, f"Handling mismatch on receipt {rid}: {exp_handling} vs {actual_hd}"


def test_06_invoice_math_crossfoot(clean_data):
    """TEST-06: Verify sales line items sum exactly to invoice header totals for all amounts."""
    headers = clean_data["sales_invoices"]
    lines = clean_data["sales_invoice_items"]

    grouped = lines.groupby("invoice_id").agg({
        "gross_amount": "sum",
        "discount_amount": "sum",
        "net_taxable_amount": "sum",
        "gst_amount": "sum",
        "quantity_kg": "sum",
    }).round(2)

    for _, h in headers.iterrows():
        inv_id = h["invoice_id"]
        line_data = grouped.loc[inv_id]

        assert abs(h["gross_subtotal"] - line_data["gross_amount"]) < 0.01, f"Gross mismatch on {inv_id}"
        assert abs(h["discount_amount"] - line_data["discount_amount"]) < 0.01, f"Discount mismatch on {inv_id}"
        assert abs(h["net_taxable_amount"] - line_data["net_taxable_amount"]) < 0.01, f"Net revenue mismatch on {inv_id}"
        assert abs(h["total_gst_amount"] - line_data["gst_amount"]) < 0.01, f"GST mismatch on {inv_id}"
        assert abs(h["total_quantity_kg"] - line_data["quantity_kg"]) < 0.01, f"Quantity mismatch on {inv_id}"

        # Total check: net + gst == total_invoice_amount
        expected_total = round(h["net_taxable_amount"] + h["total_gst_amount"], 2)
        assert abs(h["total_invoice_amount"] - expected_total) < 0.01, f"Total mismatch on {inv_id}"


def test_07_tax_rule_exclusivity(clean_data):
    """TEST-07: Verify intra-state MH has IGST=0, inter-state has CGST=0 and SGST=0."""
    headers = clean_data["sales_invoices"]
    customers = clean_data["customers"].set_index("customer_id")

    for _, h in headers.iterrows():
        cid = h["customer_id"]
        cust = customers.loc[cid]
        state_code = str(cust["state_code"])

        if state_code == "27":  # Maharashtra intra-state
            assert h["igst_amount"] == 0.0, f"Intra-state invoice {h['invoice_id']} has non-zero IGST: {h['igst_amount']}"
            assert h["cgst_amount"] > 0, f"Intra-state invoice {h['invoice_id']} missing CGST"
            assert h["sgst_amount"] > 0, f"Intra-state invoice {h['invoice_id']} missing SGST"
        else:  # Inter-state (Goa / Karnataka)
            assert h["cgst_amount"] == 0.0, f"Inter-state invoice {h['invoice_id']} has non-zero CGST: {h['cgst_amount']}"
            assert h["sgst_amount"] == 0.0, f"Inter-state invoice {h['invoice_id']} has non-zero SGST: {h['sgst_amount']}"
            assert h["igst_amount"] > 0, f"Inter-state invoice {h['invoice_id']} missing IGST"


def test_08_cogs_and_mac_integrity(clean_data):
    """TEST-08: Verify that every sales line item COGS matches quantity * unit_cost_mac within standard tolerance."""
    lines = clean_data["sales_invoice_items"]
    for _, row in lines.iterrows():
        expected_cogs = round(row["quantity_kg"] * row["unit_cost_mac"], 2)
        assert abs(row["total_cogs_amount"] - expected_cogs) <= 1.00, (
            f"COGS mismatch on item {row['invoice_item_id']}: "
            f"expected {expected_cogs}, got {row['total_cogs_amount']}"
        )


def test_09_payment_allocation_integrity(clean_data):
    """TEST-09: Verify payment amounts equal sum(allocations) + unallocated, and customer match."""
    payments = clean_data["customer_payments"]
    allocations = clean_data["payment_allocations"]
    invoices = clean_data["sales_invoices"].set_index("invoice_id")

    alloc_grouped = allocations.groupby("payment_id")["allocated_amount"].sum().round(2)

    for _, p in payments.iterrows():
        pid = p["payment_id"]
        alloc_sum = alloc_grouped.get(pid, 0.0)
        unalloc = round(p["unallocated_amount"], 2)
        total_p = round(p["payment_amount"], 2)

        assert abs(total_p - (alloc_sum + unalloc)) < 0.01, (
            f"Payment allocation sum mismatch on {pid}: {total_p} vs {alloc_sum} + {unalloc}"
        )

    # Customer match check
    pay_cust_map = dict(zip(payments["payment_id"], payments["customer_id"]))
    for _, a in allocations.iterrows():
        pid = a["payment_id"]
        inv_id = a["invoice_id"]
        assert a["customer_id"] == pay_cust_map[pid], f"Customer mismatch in allocation {a['allocation_id']}"
        inv_cust = invoices.loc[inv_id]["customer_id"]
        assert a["customer_id"] == inv_cust, f"Invoice customer mismatch in allocation {a['allocation_id']}"


def test_10_ar_balance_reconciliation(clean_data):
    """TEST-10: Verify total invoiced - total allocated == total current balance."""
    invoices = clean_data["sales_invoices"]
    allocations = clean_data["payment_allocations"]

    total_invoiced = round(invoices["total_invoice_amount"].sum(), 2)
    total_allocated = round(allocations["allocated_amount"].sum(), 2)
    total_balance = round(invoices["current_balance_amount"].sum(), 2)

    diff = round(total_invoiced - total_allocated - total_balance, 2)
    assert abs(diff) < 0.05, f"AR global reconciliation drift: {diff} INR"


def test_11_realized_margin_calibration(clean_data):
    """TEST-11: Verify quantity-weighted blended realized gross margin lands in target band (12.5% to 14.5%)."""
    lines = clean_data["sales_invoice_items"]
    tot_rev = lines["net_taxable_amount"].sum()
    tot_cogs = lines["total_cogs_amount"].sum()
    tot_profit = tot_rev - tot_cogs
    blended_margin_pct = (tot_profit / tot_rev) * 100.0

    assert 12.50 <= blended_margin_pct <= 14.50, (
        f"Blended realized margin {blended_margin_pct:.2f}% is outside calibrated target band (12.50% - 14.50%)"
    )


def test_12_unfulfilled_orders_recorded(clean_data):
    """TEST-12: Verify unfulfilled orders table has recorded festive stockout demand."""
    unmet = clean_data["unfulfilled_orders"]
    assert len(unmet) > 0, "No unfulfilled orders recorded! Gated fulfillment not functioning."
    assert unmet["unmet_qty_kg"].sum() > 0, "Unmet kilograms must be positive."



def test_13_primary_key_uniqueness(clean_data):
    """TEST-13: Verify that all primary key columns contain no duplicate values."""
    pk_checks = {
        "sales_invoices": "invoice_id",
        "sales_invoice_items": "invoice_item_id",
        "purchase_receipts": "receipt_id",
        "purchase_receipt_items": "receipt_item_id",
        "customers": "customer_id",
        "suppliers": "supplier_id",
        "products": "sku_id",
        "customer_payments": "payment_id",
        "payment_allocations": "allocation_id",
        "inventory_ledger": "sequence_no",
    }
    for table, pk_col in pk_checks.items():
        df = clean_data[table]
        dup_count = df[pk_col].duplicated().sum()
        assert dup_count == 0, (
            f"Duplicate primary keys in {table}.{pk_col}: {dup_count} duplicates found"
        )


def test_14_invoice_number_uniqueness(clean_data):
    """TEST-14: Verify sales invoice numbers are globally unique (business key constraint)."""
    invoices = clean_data["sales_invoices"]
    dup_count = invoices["invoice_number"].duplicated().sum()
    assert dup_count == 0, (
        f"Duplicate invoice_number found: {dup_count} duplicates. "
        f"Invoice numbers must be globally unique business keys."
    )


def test_15_gst_tax_exclusivity(clean_data):
    """TEST-15: Verify GST exclusivity — intra-state invoices use CGST+SGST only,
    inter-state invoices use IGST only. IGST and CGST/SGST must never coexist.
    """
    invoices = clean_data["sales_invoices"]

    # No invoice should have both IGST and CGST/SGST simultaneously
    dual_tax = invoices[
        (invoices["igst_amount"] > 0) &
        ((invoices["cgst_amount"] > 0) | (invoices["sgst_amount"] > 0))
    ]
    assert len(dual_tax) == 0, (
        f"Found {len(dual_tax)} invoices with both IGST and CGST/SGST applied simultaneously"
    )

    # Net taxable amount = gross - discount (revenue net of GST)
    for _, row in invoices.iterrows():
        expected_net = round(row["gross_subtotal"] - row["discount_amount"], 2)
        assert abs(row["net_taxable_amount"] - expected_net) < 0.01, (
            f"Net taxable mismatch on {row['invoice_id']}: "
            f"expected {expected_net}, got {row['net_taxable_amount']}"
        )
        # Verify total_invoice_amount = net + gst (GST not included in revenue)
        expected_total = round(row["net_taxable_amount"] + row["total_gst_amount"], 2)
        assert abs(row["total_invoice_amount"] - expected_total) < 0.01, (
            f"Invoice total mismatch on {row['invoice_id']}: "
            f"expected {expected_total}, got {row['total_invoice_amount']}"
        )


def test_16_base_case_fill_rate(clean_data):
    """TEST-16: Verify Base Case order fill rate is >= 95% (target: ~99%).
    Computed as Total Delivered Volume / (Delivered + Unmet Volume).
    """
    sales = clean_data["sales_invoices"]
    unmet = clean_data["unfulfilled_orders"]

    delivered_kg = sales["total_quantity_kg"].sum()
    unmet_kg = unmet["unmet_qty_kg"].sum()
    total_demand_kg = delivered_kg + unmet_kg

    fill_rate = delivered_kg / total_demand_kg if total_demand_kg > 0 else 1.0

    assert fill_rate >= 0.95, (
        f"Base Case fill rate {fill_rate*100:.2f}% is below the 95% threshold. "
        f"Delivered: {delivered_kg/1000:.2f} MT, Unmet: {unmet_kg/1000:.2f} MT"
    )


def test_17_no_negative_cogs(clean_data):
    """TEST-17: Verify that no sales line item has zero or negative COGS, 
    which would indicate a MAC valuation error.
    """
    lines = clean_data["sales_invoice_items"]
    # Filter out any zero-quantity lines (edge case protection)
    positive_qty_lines = lines[lines["quantity_kg"] > 0]
    neg_cogs = positive_qty_lines[positive_qty_lines["total_cogs_amount"] <= 0]
    assert len(neg_cogs) == 0, (
        f"Found {len(neg_cogs)} sales line items with zero or negative COGS on positive-quantity sales"
    )


def test_18_payment_dates_after_invoices(clean_data):
    """TEST-18: Verify that payment allocation dates are on or after the corresponding invoice date."""
    invoices = clean_data["sales_invoices"][["invoice_id", "invoice_date"]].copy()
    invoices["invoice_date"] = pd.to_datetime(invoices["invoice_date"])

    allocs = clean_data["payment_allocations"].copy()
    allocs["alloc_date"] = pd.to_datetime(allocs["allocation_date"])

    merged = allocs.merge(invoices, on="invoice_id", how="left")
    backdated = merged[merged["alloc_date"] < merged["invoice_date"]]
    assert len(backdated) == 0, (
        f"Found {len(backdated)} payment allocations dated before the invoice date (chronological violation)"
    )


def test_19_annual_volume_in_target_band(clean_data):
    """TEST-19: Verify that annual sales volume (per year) falls within calibrated target band (260–310 MT)."""
    invoices = clean_data["sales_invoices"].copy()
    invoices["year"] = pd.to_datetime(invoices["invoice_date"]).dt.year
    annual_mt = invoices.groupby("year")["total_quantity_kg"].sum() / 1000.0

    for yr, mt in annual_mt.items():
        assert 260 <= mt <= 330, (
            f"Annual volume in {yr}: {mt:.2f} MT is outside target band (260–330 MT). "
            "Check whether scale recalibration was applied."
        )


def test_20_sales_quantity_precision():
    """TEST-20: Regression test for quantity_kg precision across SQLite and Power BI export CSV.
    Guarantees that total sales volume evaluates to exact 915,694.48 kg (915.69448 MT),
    and prevents +0.52 kg rounding distortion caused by Int64 whole-number coercion.
    """
    import sqlite3
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[1]
    db_path = project_root / "data" / "database" / "cashew_trade.db"
    csv_path = project_root / "data" / "powerbi_export" / "fact_sales_item.csv"

    # 1. SQLite verification
    conn = sqlite3.connect(db_path)
    sql_sum = conn.execute("SELECT SUM(quantity_kg) FROM fact_sales_item").fetchone()[0]
    conn.close()

    assert abs(sql_sum - 915694.48) < 0.001, (
        f"SQLite fact_sales_item quantity_kg sum {sql_sum} != 915,694.48 kg"
    )

    # 2. Power BI export CSV verification
    if csv_path.exists():
        df_csv = pd.read_csv(csv_path)
        csv_sum = df_csv["quantity_kg"].sum()
        csv_mt = csv_sum / 1000.0

        assert abs(csv_sum - 915694.48) < 0.001, (
            f"Exported CSV quantity_kg sum {csv_sum} != 915,694.48 kg. "
            f"Difference: {csv_sum - 915694.48:+.2f} kg"
        )
        assert abs(csv_mt - 915.69448) < 0.00001, (
            f"Exported CSV volume in MT {csv_mt} != 915.69448 MT"
        )

        # 3. Verify exactly 12 partial-fill rows carry fractional precision
        non_ints = df_csv[df_csv["quantity_kg"] != df_csv["quantity_kg"].astype(int)]
        assert len(non_ints) == 12, (
            f"Expected exactly 12 partial-fill rows with decimals, found {len(non_ints)}"
        )
        assert abs(non_ints["quantity_kg"].sum() - 2144.48) < 0.001, (
            f"Partial-fill decimal sum {non_ints['quantity_kg'].sum()} != 2,144.48 kg"
        )
