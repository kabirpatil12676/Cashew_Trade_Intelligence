"""
Payment and FIFO Allocation Engine for Konkan Kernel Traders
Generates customer remittances and settles open sales invoices in strict FIFO sequence.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple


def generate_payments_and_allocations(
    sales_invoices_df: pd.DataFrame,
    customers_df: pd.DataFrame,
    rng: np.random.Generator,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Simulate customer cash remittances and allocate payments to open invoices using strict FIFO.
    Returns:
        customer_payments_df,
        payment_allocations_df,
        updated_sales_invoices_df (with current_paid_amount, current_balance_amount, current_status)
    """
    cust_map = {row["customer_id"]: row for _, row in customers_df.iterrows()}
    
    # Sort invoices chronologically
    invoices = sales_invoices_df.sort_values(by=["invoice_date", "invoice_id"]).copy()
    
    # Group invoices by customer
    cust_invoices: Dict[str, List[Dict[str, Any]]] = {}
    for _, row in invoices.iterrows():
        cid = row["customer_id"]
        if cid not in cust_invoices:
            cust_invoices[cid] = []
        cust_invoices[cid].append({
            "invoice_id": row["invoice_id"],
            "invoice_date": row["invoice_date"],
            "due_date": row["due_date"],
            "total_invoice_amount": float(row["total_invoice_amount"]),
            "current_balance": float(row["total_invoice_amount"]),
            "allocated_total": 0.0,
        })

    payments: List[Dict[str, Any]] = []
    allocations: List[Dict[str, Any]] = []

    payment_counter = 0
    allocation_counter = 0

    payment_modes = ["RTGS", "NEFT", "Cheque / Clearing", "UPI / Spot"]
    mode_weights = [0.45, 0.40, 0.12, 0.03]

    banks = ["HDFC", "SBIN", "ICIC", "KKBK", "UTIB"]

    # For each customer, simulate payment arrivals across the timeline
    for cid, inv_list in cust_invoices.items():
        customer = cust_map[cid]
        tier = customer["customer_tier"]
        credit_terms = int(customer["credit_terms_days"])

        # Punctuality and delay characteristics
        if tier == "Tier 1":
            base_delay_days = credit_terms + rng.integers(-3, 8)
            lump_sum_prob = 0.30
        elif tier == "Tier 2":
            base_delay_days = credit_terms + rng.integers(0, 18)
            lump_sum_prob = 0.40
        else:
            base_delay_days = credit_terms + rng.integers(2, 35)
            lump_sum_prob = 0.50

        # Cluster invoices into payment remittances
        idx = 0
        while idx < len(inv_list):
            inv = inv_list[idx]
            inv_date = datetime.strptime(inv["invoice_date"], "%Y-%m-%d")

            # Remittance date
            delay = int(max(1, rng.normal(base_delay_days, 5)))
            pay_dt = inv_date + timedelta(days=delay)
            # Cannot exceed simulation end date + 30 days
            if pay_dt > datetime(2026, 1, 31):
                pay_dt = datetime(2025, 12, 31)

            pay_date_str = pay_dt.strftime("%Y-%m-%d")

            # Determine remittance amount
            # Either exact payment for 1 to 3 invoices, or round payment
            unpaid_invoices_until_now = [
                i for i in inv_list 
                if i["current_balance"] > 0 and i["invoice_date"] <= pay_date_str
            ]

            if not unpaid_invoices_until_now:
                idx += 1
                continue

            # Pay exact single invoice, bundle of invoices, or round partial payment
            r_type = rng.uniform(0, 1)
            if r_type < 0.50:
                # Pay exact single invoice
                target_inv = unpaid_invoices_until_now[0]
                remittance_amount = round(target_inv["current_balance"], 2)
            elif r_type < 0.80 and len(unpaid_invoices_until_now) >= 2:
                # Pay exact two invoices
                remittance_amount = round(
                    unpaid_invoices_until_now[0]["current_balance"] + 
                    unpaid_invoices_until_now[1]["current_balance"], 2
                )
            else:
                # Partial / round lump sum payment (e.g., ₹100k, ₹250k, ₹500k)
                first_bal = unpaid_invoices_until_now[0]["current_balance"]
                round_bases = [50000, 100000, 200000, 500000]
                possible_rounds = [b for b in round_bases if b <= first_bal * 1.5]
                if possible_rounds:
                    remittance_amount = float(rng.choice(possible_rounds))
                else:
                    remittance_amount = round(first_bal * rng.uniform(0.7, 1.0), 2)

            if remittance_amount <= 0:
                idx += 1
                continue

            payment_counter += 1
            pmt_id = f"PMT-{payment_counter:07d}"
            mode = rng.choice(payment_modes, p=mode_weights)
            bank = rng.choice(banks)
            ref_num = f"{bank}R{pay_dt.strftime('%Y%m%d')}{payment_counter:05d}"

            # FIFO ALLOCATION ENGINE
            remaining_to_allocate = remittance_amount
            for target_inv in unpaid_invoices_until_now:
                if remaining_to_allocate <= 0:
                    break

                open_bal = target_inv["current_balance"]
                if open_bal <= 0:
                    continue

                if remaining_to_allocate >= open_bal:
                    alloc_amt = open_bal
                    target_inv["current_balance"] = 0.0
                    target_inv["allocated_total"] = round(target_inv["allocated_total"] + alloc_amt, 2)
                    remaining_to_allocate = round(remaining_to_allocate - alloc_amt, 2)
                else:
                    alloc_amt = remaining_to_allocate
                    target_inv["current_balance"] = round(open_bal - alloc_amt, 2)
                    target_inv["allocated_total"] = round(target_inv["allocated_total"] + alloc_amt, 2)
                    remaining_to_allocate = 0.0

                allocation_counter += 1
                alloc_id = f"ALOC-{allocation_counter:08d}"

                allocations.append({
                    "allocation_id": alloc_id,
                    "payment_id": pmt_id,
                    "invoice_id": target_inv["invoice_id"],
                    "customer_id": cid,
                    "allocation_date": pay_date_str,
                    "allocated_amount": alloc_amt,
                })

            unallocated_amt = round(remaining_to_allocate, 2)

            payments.append({
                "payment_id": pmt_id,
                "customer_id": cid,
                "payment_date": pay_date_str,
                "payment_amount": remittance_amount,
                "payment_mode": mode,
                "reference_number": ref_num,
                "unallocated_amount": unallocated_amt,
            })

            idx += 1

    # Map current status back to sales invoices
    balance_lookup = {}
    for cid, inv_list in cust_invoices.items():
        for inv in inv_list:
            balance_lookup[inv["invoice_id"]] = {
                "paid_amount": round(inv["allocated_total"], 2),
                "balance_amount": round(inv["current_balance"], 2),
            }

    updated_invoices = sales_invoices_df.copy()
    updated_invoices["current_paid_amount"] = updated_invoices["invoice_id"].map(
        lambda x: balance_lookup.get(x, {}).get("paid_amount", 0.0)
    )
    updated_invoices["current_balance_amount"] = updated_invoices["invoice_id"].map(
        lambda x: balance_lookup.get(x, {}).get("balance_amount", 0.0)
    )
    
    def get_status(row):
        bal = row["current_balance_amount"]
        tot = row["total_invoice_amount"]
        if bal <= 0.001:
            return "Paid"
        elif bal < tot:
            return "Partial"
        else:
            return "Unpaid"

    updated_invoices["current_payment_status"] = updated_invoices.apply(get_status, axis=1)

    return (
        pd.DataFrame(payments),
        pd.DataFrame(allocations),
        updated_invoices,
    )

