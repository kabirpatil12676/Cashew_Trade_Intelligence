"""
Chronological Simulation Engine for Konkan Kernel Traders
Simulates Procurement, Inventory Ledger, FIFO Layers, Sales, Gated Fulfillment,
Unmet Demand, and Shrinkage across 2023-01-01 to 2025-12-31.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
from src.config.parameters import (
    PRODUCT_CATALOG,
    CHANNEL_PROFILES,
    TIER_PROFILES,
    SEASONAL_DEMAND_FACTORS,
    SEASONAL_PROCUREMENT_FACTORS,
    QUARTERLY_SHRINKAGE_RATE,
    DEFAULT_FREIGHT_PER_KG_BY_TIER,
    DEFAULT_HANDLING_PER_KG,
    START_DATE,
    END_DATE,
)


def run_simulation(
    customers_df: pd.DataFrame,
    suppliers_df: pd.DataFrame,
    geography_df: pd.DataFrame,
    rng: np.random.Generator,
    scenario: str = "base",
) -> Tuple[
    pd.DataFrame,  # purchase_receipts
    pd.DataFrame,  # purchase_receipt_items
    pd.DataFrame,  # sales_invoices
    pd.DataFrame,  # sales_invoice_items
    pd.DataFrame,  # inventory_ledger
    pd.DataFrame,  # inventory_layers
    pd.DataFrame,  # unfulfilled_orders
    pd.DataFrame,  # fact_inventory_daily
]:
    """
    Execute deterministic chronological simulation of the wholesale cashew trading business.
    """
    dates = pd.date_range(start=START_DATE, end=END_DATE, freq="D")

    # Fast lookup structures
    geo_map = {row["city_name"]: row for _, row in geography_df.iterrows()}
    supp_map = {row["supplier_id"]: row for _, row in suppliers_df.iterrows()}
    cust_map = {row["customer_id"]: row for _, row in customers_df.iterrows()}

    # Group suppliers by type/city for smart replenishment
    all_supplier_ids = list(supp_map.keys())

    # SKU state machine
    sku_state: Dict[str, Dict[str, Any]] = {}
    sku_meta: Dict[str, Dict[str, Any]] = {}
    for p in PRODUCT_CATALOG:
        sku_id = p["sku_id"]
        sku_meta[sku_id] = p
        init_qty = p["initial_stock_kg"]
        std_cost = p["standard_cost_inr"]
        init_val = round(init_qty * std_cost, 2)
        sku_state[sku_id] = {
            "balance_qty": init_qty,
            "inventory_value": init_val,
            "mac": std_cost,
            "pending_inward_kg": 0.0,
        }

    # Data collections
    purchase_receipts: List[Dict[str, Any]] = []
    purchase_receipt_items: List[Dict[str, Any]] = []
    sales_invoices: List[Dict[str, Any]] = []
    sales_invoice_items: List[Dict[str, Any]] = []
    inventory_ledger: List[Dict[str, Any]] = []
    inventory_layers: List[Dict[str, Any]] = []
    unfulfilled_orders: List[Dict[str, Any]] = []
    daily_snapshots: List[Dict[str, Any]] = []

    # Sequence and ID counters
    seq_counter = 0
    receipt_counter = 0
    receipt_item_counter = 0
    invoice_counter = 0
    invoice_item_counter = 0
    layer_counter = 0
    unmet_counter = 0

    # 1. Initialize OPENING BALANCE at t = 0 (2023-01-01 00:00:00)
    for p in PRODUCT_CATALOG:
        sku_id = p["sku_id"]
        seq_counter += 1
        layer_counter += 1
        init_qty = p["initial_stock_kg"]
        std_cost = p["standard_cost_inr"]
        init_val = round(init_qty * std_cost, 2)

        # Ledger row
        inventory_ledger.append({
            "entry_id": f"LEDG-{seq_counter:09d}",
            "sequence_no": seq_counter,
            "transaction_timestamp": "2023-01-01 00:00:00",
            "transaction_type": "OPENING_BALANCE",
            "reference_type": "SETUP",
            "reference_id": "SETUP-2023",
            "reference_item_id": f"SETUP-{sku_id}",
            "sku_id": sku_id,
            "quantity_in_kg": init_qty,
            "quantity_out_kg": 0.0,
            "balance_qty_kg": init_qty,
            "transaction_unit_cost": std_cost,
            "inventory_value": init_val,
            "moving_avg_cost": std_cost,
        })

        # Initial layer
        inventory_layers.append({
            "layer_id": f"LAY-{layer_counter:08d}",
            "receipt_id": "SETUP-2023",
            "receipt_date": "2023-01-01",
            "supplier_id": "SUPP-001",
            "sku_id": sku_id,
            "initial_qty_kg": init_qty,
            "remaining_qty_kg": init_qty,
            "landed_unit_cost": std_cost,
            "is_depleted": False,
        })

    # Inward pipeline: scheduled arrivals mapped by date string 'YYYY-MM-DD'
    scheduled_deliveries: Dict[str, List[Dict[str, Any]]] = {}

    # Customer order frequency state (tracks last order date per customer)
    cust_last_order: Dict[str, datetime] = {}
    for cid in cust_map:
        cust_last_order[cid] = dates[0] - timedelta(days=int(rng.integers(1, 20)))

    # Main Chronological Simulation Loop (1,096 days)
    for current_dt in dates:
        current_date_str = current_dt.strftime("%Y-%m-%d")
        month = current_dt.month
        is_quarter_end = current_dt.is_quarter_end

        # Multipliers
        demand_factor = SEASONAL_DEMAND_FACTORS.get(month, 1.0)
        proc_price_factor = SEASONAL_PROCUREMENT_FACTORS.get(month, 1.0)

        # ---------------------------------------------------------
        # STEP A: Process Scheduled Inward Purchase Deliveries Arriving Today
        # ---------------------------------------------------------
        if current_date_str in scheduled_deliveries:
            todays_deliveries = scheduled_deliveries[current_date_str]
            for po in todays_deliveries:
                receipt_counter += 1
                grn_id = f"GRN-{receipt_counter:06d}"
                po_num = po["po_number"]
                supp_id = po["supplier_id"]
                supplier = supp_map[supp_id]
                supp_city = geo_map.get(supplier["city"], {"logistics_tier": "Regional Near (51-200km)"})
                logistics_tier = supp_city["logistics_tier"]

                freight_rate_per_kg = DEFAULT_FREIGHT_PER_KG_BY_TIER.get(logistics_tier, 11.0)
                handling_rate_per_kg = DEFAULT_HANDLING_PER_KG

                items_in_po = po["items"]
                total_receipt_qty = sum(item["quantity_kg"] for item in items_in_po)
                total_freight = round(total_receipt_qty * freight_rate_per_kg, 2)
                total_handling = round(total_receipt_qty * handling_rate_per_kg, 2)

                # Apportion freight and handling with residual plug on final line
                allocated_freight_sum = 0.0
                allocated_handling_sum = 0.0
                receipt_subtotal = 0.0
                receipt_gst = 0.0

                num_lines = len(items_in_po)
                for line_idx, item in enumerate(items_in_po, start=1):
                    receipt_item_counter += 1
                    grni_id = f"GRNI-{receipt_item_counter:08d}"
                    sku_id = item["sku_id"]
                    qty_kg = item["quantity_kg"]
                    base_price = item["base_unit_price"]
                    base_amt = round(qty_kg * base_price, 2)
                    receipt_subtotal += base_amt

                    # Freight & handling allocation
                    if line_idx < num_lines:
                        alloc_fr = round(total_freight * (qty_kg / total_receipt_qty), 2)
                        alloc_hd = round(total_handling * (qty_kg / total_receipt_qty), 2)
                        allocated_freight_sum += alloc_fr
                        allocated_handling_sum += alloc_hd
                    else:
                        # Residual plug on last line
                        alloc_fr = round(total_freight - allocated_freight_sum, 2)
                        alloc_hd = round(total_handling - allocated_handling_sum, 2)

                    landed_amt = round(base_amt + alloc_fr + alloc_hd, 2)
                    landed_unit_cost = round(landed_amt / qty_kg, 4)

                    gst_rate = sku_meta[sku_id]["gst_rate_pct"]
                    line_gst = round(base_amt * (gst_rate / 100.0), 2)
                    receipt_gst += line_gst

                    # Append receipt item
                    purchase_receipt_items.append({
                        "receipt_item_id": grni_id,
                        "receipt_id": grn_id,
                        "sku_id": sku_id,
                        "quantity_kg": qty_kg,
                        "base_unit_price": base_price,
                        "base_amount": base_amt,
                        "allocated_freight": alloc_fr,
                        "allocated_handling": alloc_hd,
                        "landed_cost_amount": landed_amt,
                        "landed_unit_cost": landed_unit_cost,
                        "gst_rate_pct": gst_rate,
                        "gst_amount": line_gst,
                    })

                    # UPDATE SKU STATE & INVENTORY LEDGER
                    seq_counter += 1
                    s = sku_state[sku_id]
                    prev_qty = s["balance_qty"]
                    prev_val = s["inventory_value"]

                    new_qty = round(prev_qty + qty_kg, 2)
                    new_val = round(prev_val + landed_amt, 2)
                    new_mac = round(new_val / new_qty, 4) if new_qty > 0 else s["mac"]

                    s["balance_qty"] = new_qty
                    s["inventory_value"] = new_val
                    s["mac"] = new_mac
                    s["pending_inward_kg"] = max(0.0, s["pending_inward_kg"] - qty_kg)

                    # Ledger row
                    inventory_ledger.append({
                        "entry_id": f"LEDG-{seq_counter:09d}",
                        "sequence_no": seq_counter,
                        "transaction_timestamp": f"{current_date_str} 08:30:00",
                        "transaction_type": "INWARD_RECEIPT",
                        "reference_type": "PURCHASE_RECEIPT",
                        "reference_id": grn_id,
                        "reference_item_id": grni_id,
                        "sku_id": sku_id,
                        "quantity_in_kg": qty_kg,
                        "quantity_out_kg": 0.0,
                        "balance_qty_kg": new_qty,
                        "transaction_unit_cost": landed_unit_cost,
                        "inventory_value": new_val,
                        "moving_avg_cost": new_mac,
                    })

                    # Add to FIFO layer table
                    layer_counter += 1
                    inventory_layers.append({
                        "layer_id": f"LAY-{layer_counter:08d}",
                        "receipt_id": grn_id,
                        "receipt_date": current_date_str,
                        "supplier_id": supp_id,
                        "sku_id": sku_id,
                        "initial_qty_kg": qty_kg,
                        "remaining_qty_kg": qty_kg,
                        "landed_unit_cost": landed_unit_cost,
                        "is_depleted": False,
                    })

                # Header record
                total_receipt_amt = round(receipt_subtotal + total_freight + total_handling + receipt_gst, 2)
                purchase_receipts.append({
                    "receipt_id": grn_id,
                    "po_number": po_num,
                    "supplier_id": supp_id,
                    "order_date": po["order_date"],
                    "receipt_date": current_date_str,
                    "supplier_invoice_no": f"INV/{po['order_date'][-5:].replace('-', '')}/{receipt_counter:04d}",
                    "total_quantity_kg": total_receipt_qty,
                    "subtotal_amount": receipt_subtotal,
                    "freight_charges": total_freight,
                    "handling_charges": total_handling,
                    "gst_amount": receipt_gst,
                    "total_receipt_amount": total_receipt_amt,
                    "payment_status": "Paid",
                })

        # ---------------------------------------------------------
        # STEP B: Process Daily Sales Demand & Gated Invoicing
        # ---------------------------------------------------------
        day_of_week = current_dt.isoweekday()
        day_multiplier = 0.20 if day_of_week == 7 else (0.80 if day_of_week == 6 else 1.0)

        # In stress test scenario, unexpected customer demand surge occurs during festive months
        stress_demand_boost = 1.35 if (scenario == "stress" and month in [8, 9, 10]) else 1.0
        expected_orders = max(0, rng.poisson(2.75 * demand_factor * stress_demand_boost * day_multiplier))

        if expected_orders > 0:
            eligible_cust_ids = []
            for cid, c_data in cust_map.items():
                ch_profile = CHANNEL_PROFILES[c_data["customer_channel"]]
                days_since = (current_dt - cust_last_order[cid]).days
                if days_since >= ch_profile["order_freq_days_min"]:
                    eligible_cust_ids.append(cid)

            if not eligible_cust_ids:
                eligible_cust_ids = list(cust_map.keys())

            chosen_cust_ids = rng.choice(
                eligible_cust_ids,
                size=min(expected_orders, len(eligible_cust_ids)),
                replace=False,
            )

            for cid in chosen_cust_ids:
                customer = cust_map[cid]
                cust_channel = customer["customer_channel"]
                cust_tier = customer["customer_tier"]
                cust_state_code = str(customer["state_code"])

                ch_profile = CHANNEL_PROFILES[cust_channel]
                t_profile = TIER_PROFILES[cust_tier]

                cust_last_order[cid] = current_dt

                num_skus_in_order = rng.choice([1, 2, 3, 4], p=[0.40, 0.35, 0.18, 0.07])
                candidate_skus = ch_profile["preferred_grades"]
                if len(candidate_skus) < num_skus_in_order:
                    candidate_skus = [p["sku_id"] for p in PRODUCT_CATALOG]

                order_skus = rng.choice(candidate_skus, size=min(num_skus_in_order, len(candidate_skus)), replace=False)

                order_lines_to_bill = []

                for sku_id in order_skus:
                    sku_info = sku_meta[sku_id]
                    unit_weight = sku_info["unit_weight_kg"]

                    min_q = ch_profile["order_qty_kg_min"]
                    max_q = ch_profile["order_qty_kg_max"]
                    raw_qty = rng.uniform(min_q, max_q) * demand_factor
                    requested_qty = round(round(raw_qty / unit_weight) * unit_weight, 2)
                    if requested_qty <= 0:
                        requested_qty = unit_weight

                    # GATED STOCK CHECK
                    s = sku_state[sku_id]
                    avail_qty = s["balance_qty"]

                    if avail_qty >= requested_qty:
                        supplied_qty = requested_qty
                        unmet_qty = 0.0
                    elif avail_qty > 0:
                        supplied_qty = round(avail_qty, 2)
                        unmet_qty = round(requested_qty - avail_qty, 2)
                    else:
                        supplied_qty = 0.0
                        unmet_qty = requested_qty

                    # Log unmet demand if any
                    if unmet_qty > 0:
                        unmet_counter += 1
                        reason = "STOCKOUT_ZERO_STOCK" if supplied_qty == 0 else "STOCKOUT_PARTIAL_FILL"
                        unfulfilled_orders.append({
                            "unmet_id": f"UNMET-{unmet_counter:07d}",
                            "order_date": current_date_str,
                            "customer_id": cid,
                            "sku_id": sku_id,
                            "requested_qty_kg": requested_qty,
                            "fulfilled_qty_kg": supplied_qty,
                            "unmet_qty_kg": unmet_qty,
                            "reason_code": reason,
                        })

                    # If supplied_qty > 0, prepare sales line
                    if supplied_qty > 0:
                        list_price = sku_info["base_list_price_inr"]
                        disc_min = t_profile["discount_pct_min"]
                        disc_max = t_profile["discount_pct_max"]
                        discount_pct = min(7.0, round(rng.uniform(disc_min, disc_max), 2))

                        gross_amt = round(supplied_qty * list_price, 2)
                        disc_amt = round(gross_amt * (discount_pct / 100.0), 2)
                        net_taxable = round(gross_amt - disc_amt, 2)

                        current_mac = s["mac"]
                        # Exact absorption if stock is fully sold out
                        if supplied_qty >= s["balance_qty"]:
                            cogs_amt = round(s["inventory_value"], 2)
                            actual_unit_cogs = round(cogs_amt / supplied_qty, 4) if supplied_qty > 0 else current_mac
                        else:
                            cogs_amt = round(supplied_qty * current_mac, 2)
                            actual_unit_cogs = current_mac

                        line_profit = round(net_taxable - cogs_amt, 2)

                        gst_rate = sku_info["gst_rate_pct"]
                        line_gst = round(net_taxable * (gst_rate / 100.0), 2)

                        if cust_state_code == "27":
                            cgst = round(line_gst / 2.0, 2)
                            sgst = round(line_gst - cgst, 2)
                            igst = 0.0
                        else:
                            cgst = 0.0
                            sgst = 0.0
                            igst = line_gst

                        order_lines_to_bill.append({
                            "sku_id": sku_id,
                            "quantity_kg": supplied_qty,
                            "unit_list_price": list_price,
                            "gross_amount": gross_amt,
                            "discount_pct": discount_pct,
                            "discount_amount": disc_amt,
                            "net_taxable_amount": net_taxable,
                            "unit_cost_mac": actual_unit_cogs,
                            "total_cogs_amount": cogs_amt,
                            "line_gross_profit": line_profit,
                            "gst_rate_pct": gst_rate,
                            "gst_amount": line_gst,
                            "cgst_amount": cgst,
                            "sgst_amount": sgst,
                            "igst_amount": igst,
                        })

                # If at least one item was fulfilled, create the commercial invoice!
                if order_lines_to_bill:
                    invoice_counter += 1
                    sinv_id = f"SINV-{invoice_counter:07d}"
                    inv_number = f"KKT/{current_dt.strftime('%y')}-{(current_dt.year % 100) + 1:02d}/{invoice_counter:04d}"

                    due_date_str = (current_dt + timedelta(days=customer["credit_terms_days"])).strftime("%Y-%m-%d")

                    inv_total_qty = sum(l["quantity_kg"] for l in order_lines_to_bill)
                    inv_gross = sum(l["gross_amount"] for l in order_lines_to_bill)
                    inv_disc = sum(l["discount_amount"] for l in order_lines_to_bill)
                    inv_net = sum(l["net_taxable_amount"] for l in order_lines_to_bill)
                    inv_cgst = sum(l["cgst_amount"] for l in order_lines_to_bill)
                    inv_sgst = sum(l["sgst_amount"] for l in order_lines_to_bill)
                    inv_igst = sum(l["igst_amount"] for l in order_lines_to_bill)
                    inv_total_gst = sum(l["gst_amount"] for l in order_lines_to_bill)
                    inv_total_amt = round(inv_net + inv_total_gst, 2)

                    sales_invoices.append({
                        "invoice_id": sinv_id,
                        "invoice_number": inv_number,
                        "customer_id": cid,
                        "invoice_date": current_date_str,
                        "due_date": due_date_str,
                        "payment_terms_days": customer["credit_terms_days"],
                        "total_quantity_kg": inv_total_qty,
                        "gross_subtotal": inv_gross,
                        "discount_amount": inv_disc,
                        "net_taxable_amount": inv_net,
                        "cgst_amount": inv_cgst,
                        "sgst_amount": inv_sgst,
                        "igst_amount": inv_igst,
                        "total_gst_amount": inv_total_gst,
                        "total_invoice_amount": inv_total_amt,
                    })

                    # Write invoice line items and deduct from inventory
                    for l in order_lines_to_bill:
                        invoice_item_counter += 1
                        sinvi_id = f"SINVI-{invoice_item_counter:08d}"
                        sku_id = l["sku_id"]
                        qty_sold = l["quantity_kg"]
                        cogs = l["total_cogs_amount"]

                        sales_invoice_items.append({
                            "invoice_item_id": sinvi_id,
                            "invoice_id": sinv_id,
                            "sku_id": sku_id,
                            "quantity_kg": qty_sold,
                            "unit_list_price": l["unit_list_price"],
                            "gross_amount": l["gross_amount"],
                            "discount_pct": l["discount_pct"],
                            "discount_amount": l["discount_amount"],
                            "net_taxable_amount": l["net_taxable_amount"],
                            "unit_cost_mac": l["unit_cost_mac"],
                            "total_cogs_amount": cogs,
                            "line_gross_profit": l["line_gross_profit"],
                            "gst_rate_pct": l["gst_rate_pct"],
                            "gst_amount": l["gst_amount"],
                        })

                        # UPDATE SKU STATE & INVENTORY LEDGER
                        seq_counter += 1
                        s = sku_state[sku_id]
                        prev_qty = s["balance_qty"]
                        prev_val = s["inventory_value"]

                        new_qty = round(prev_qty - qty_sold, 2)
                        new_val = round(prev_val - cogs, 2)

                        if new_qty <= 0:
                            new_qty = 0.0
                            new_val = 0.0

                        s["balance_qty"] = new_qty
                        s["inventory_value"] = new_val

                        inventory_ledger.append({
                            "entry_id": f"LEDG-{seq_counter:09d}",
                            "sequence_no": seq_counter,
                            "transaction_timestamp": f"{current_date_str} 14:15:00",
                            "transaction_type": "OUTWARD_SALE",
                            "reference_type": "SALES_INVOICE",
                            "reference_id": sinv_id,
                            "reference_item_id": sinvi_id,
                            "sku_id": sku_id,
                            "quantity_in_kg": 0.0,
                            "quantity_out_kg": qty_sold,
                            "balance_qty_kg": new_qty,
                            "transaction_unit_cost": l["unit_cost_mac"],
                            "inventory_value": new_val,
                            "moving_avg_cost": s["mac"],
                        })

                        # Deplete physical FIFO layers
                        remaining_to_deplete = qty_sold
                        for layer in inventory_layers:
                            if layer["sku_id"] == sku_id and not layer["is_depleted"]:
                                cur_rem = layer["remaining_qty_kg"]
                                if cur_rem <= remaining_to_deplete:
                                    remaining_to_deplete = round(remaining_to_deplete - cur_rem, 2)
                                    layer["remaining_qty_kg"] = 0.0
                                    layer["is_depleted"] = True
                                else:
                                    layer["remaining_qty_kg"] = round(cur_rem - remaining_to_deplete, 2)
                                    remaining_to_deplete = 0.0
                                    break

        # ---------------------------------------------------------
        # STEP C: Natural Moisture Shrinkage at Quarter-End
        # ---------------------------------------------------------
        if is_quarter_end:
            for sku_id, s in sku_state.items():
                cur_qty = s["balance_qty"]
                if cur_qty > 200.0:
                    shrink_qty = round(cur_qty * QUARTERLY_SHRINKAGE_RATE, 2)
                    if shrink_qty > 0:
                        current_mac = s["mac"]
                        if shrink_qty >= cur_qty:
                            shrink_loss = round(s["inventory_value"], 2)
                        else:
                            shrink_loss = round(shrink_qty * current_mac, 2)

                        seq_counter += 1
                        new_qty = round(cur_qty - shrink_qty, 2)
                        new_val = round(s["inventory_value"] - shrink_loss, 2)

                        if new_qty <= 0:
                            new_qty = 0.0
                            new_val = 0.0

                        s["balance_qty"] = new_qty
                        s["inventory_value"] = new_val

                        inventory_ledger.append({
                            "entry_id": f"LEDG-{seq_counter:09d}",
                            "sequence_no": seq_counter,
                            "transaction_timestamp": f"{current_date_str} 19:00:00",
                            "transaction_type": "ADJUSTMENT_SHRINKAGE",
                            "reference_type": "ADJUSTMENT",
                            "reference_id": f"ADJ-SHRINK-{current_dt.strftime('%Y%m')}",
                            "reference_item_id": f"ADJ-{sku_id}",
                            "sku_id": sku_id,
                            "quantity_in_kg": 0.0,
                            "quantity_out_kg": shrink_qty,
                            "balance_qty_kg": new_qty,
                            "transaction_unit_cost": current_mac,
                            "inventory_value": new_val,
                            "moving_avg_cost": current_mac,
                        })

                        # Deplete from oldest layer
                        rem_shrink = shrink_qty
                        for layer in inventory_layers:
                            if layer["sku_id"] == sku_id and not layer["is_depleted"]:
                                cur_rem = layer["remaining_qty_kg"]
                                if cur_rem <= rem_shrink:
                                    rem_shrink = round(rem_shrink - cur_rem, 2)
                                    layer["remaining_qty_kg"] = 0.0
                                    layer["is_depleted"] = True
                                else:
                                    layer["remaining_qty_kg"] = round(cur_rem - rem_shrink, 2)
                                    rem_shrink = 0.0
                                    break

        # ---------------------------------------------------------
        # STEP D: Reorder / Procurement Triggering
        # ---------------------------------------------------------
        next_month = (month % 12) + 1
        next_demand = SEASONAL_DEMAND_FACTORS.get(next_month, 1.0)
        seasonal_prep = max(1.0, next_demand)

        for sku_id, s in sku_state.items():
            reorder_lvl = sku_meta[sku_id]["reorder_level_kg"]
            safety_lvl = sku_meta[sku_id]["safety_stock_kg"]

            # In Base Case, seasonal pre-stocking raises reorder threshold ahead of demand spikes
            if scenario == "stress":
                eff_reorder_lvl = reorder_lvl
            else:
                eff_reorder_lvl = reorder_lvl * (1.30 if seasonal_prep >= 1.4 else 1.0)

            eff_stock = s["balance_qty"] + s["pending_inward_kg"]

            # Trigger reorder if effective stock <= reorder level, or if balance penetrates safety stock
            trigger_reorder = (eff_stock <= eff_reorder_lvl) or (
                scenario != "stress" and s["balance_qty"] < safety_lvl * 0.75
            )

            if trigger_reorder:
                unit_weight = sku_meta[sku_id]["unit_weight_kg"]
                mult = 2.0 if scenario == "stress" else 2.2
                if seasonal_prep >= 1.4 and scenario != "stress":
                    mult *= 1.25
                base_po_qty = reorder_lvl * mult
                po_qty = round(round(base_po_qty / unit_weight) * unit_weight, 2)

                supp_id = rng.choice(all_supplier_ids)
                supplier = supp_map[supp_id]

                # In stress scenario, supplier lead time is severely delayed during festive peak (Aug-Oct)
                if scenario == "stress" and month in [8, 9, 10]:
                    lead_days = int(supplier["lead_time_days"] + rng.integers(12, 18))
                else:
                    lead_days = int(supplier["lead_time_days"] + rng.integers(-1, 3))

                if lead_days < 2:
                    lead_days = 2

                arrival_dt = current_dt + timedelta(days=lead_days)
                arrival_date_str = arrival_dt.strftime("%Y-%m-%d")

                std_cost = sku_meta[sku_id]["standard_cost_inr"]
                supp_var = rng.uniform(0.985, 1.015)
                base_unit_price = round(std_cost * proc_price_factor * supp_var, 2)

                if arrival_date_str not in scheduled_deliveries:
                    scheduled_deliveries[arrival_date_str] = []

                matched_po = None
                for existing_po in scheduled_deliveries[arrival_date_str]:
                    if existing_po["supplier_id"] == supp_id and len(existing_po["items"]) < 4:
                        matched_po = existing_po
                        break

                if matched_po is None:
                    po_number = f"PO-{len(purchase_receipts) + len(scheduled_deliveries) + 1:06d}"
                    new_po = {
                        "po_number": po_number,
                        "supplier_id": supp_id,
                        "order_date": current_date_str,
                        "items": [{
                            "sku_id": sku_id,
                            "quantity_kg": po_qty,
                            "base_unit_price": base_unit_price,
                        }],
                    }
                    scheduled_deliveries[arrival_date_str].append(new_po)
                else:
                    matched_po["items"].append({
                        "sku_id": sku_id,
                        "quantity_kg": po_qty,
                        "base_unit_price": base_unit_price,
                    })

                s["pending_inward_kg"] += po_qty

        # ---------------------------------------------------------
        # STEP E: Record Daily Inventory Snapshot
        # ---------------------------------------------------------
        date_key = int(current_dt.strftime("%Y%m%d"))
        for sku_id, s in sku_state.items():
            daily_snapshots.append({
                "snapshot_id": f"{date_key}-{sku_id}",
                "date_key": date_key,
                "snapshot_date": current_date_str,
                "sku_id": sku_id,
                "closing_stock_kg": s["balance_qty"],
                "unit_cost_mac": s["mac"],
                "inventory_value": s["inventory_value"],
                "reorder_level_kg": sku_meta[sku_id]["reorder_level_kg"],
                "safety_stock_kg": sku_meta[sku_id]["safety_stock_kg"],
                "stockout_flag": s["balance_qty"] == 0,
                "under_reorder_flag": s["balance_qty"] <= sku_meta[sku_id]["reorder_level_kg"],
            })

    # Convert all lists to DataFrames
    return (
        pd.DataFrame(purchase_receipts),
        pd.DataFrame(purchase_receipt_items),
        pd.DataFrame(sales_invoices),
        pd.DataFrame(sales_invoice_items),
        pd.DataFrame(inventory_ledger),
        pd.DataFrame(inventory_layers),
        pd.DataFrame(unfulfilled_orders),
        pd.DataFrame(daily_snapshots),
    )
