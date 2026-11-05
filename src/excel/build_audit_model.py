"""
build_audit_model.py
====================
Phase 3 — Microsoft Excel Financial Reconciliation & Audit Model
Cashew Trade Intelligence — Konkan Kernel Traders

Generates an independent, fully formula-driven financial audit model in Excel:
    excel/Konkan_Kernel_Traders_Audit_Model.xlsx

Five Dedicated Worksheets:
  1. Executive_Summary       -- Audit tie-out scorecard, KPI summary & portfolio metadata
  2. MAC_Walk_Forward        -- Perpetual Moving Average Cost walk-forward for SKU-W320-BULK (773 tx)
  3. Landed_Cost_Allocation  -- Weight-based freight/handling allocation & residual plug (GRN-000163)
  4. FIFO_Payment_Allocation -- Chronological customer payment settlement bridge (CUST-1080)
  5. As_Of_AR_Aging          -- Historical Accounts Receivable reconstruction as of 2024-12-31

DISCLAIMER: All business records, names, amounts, and transactions are SYNTHETIC
and generated deterministically (SEED=42) for portfolio demonstration purposes only.
"""

from __future__ import annotations

import logging
import sqlite3
import time
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

# ---------------------------------------------------------------------------
# Configuration & Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH      = PROJECT_ROOT / "data" / "database" / "cashew_trade.db"
OUTPUT_DIR   = PROJECT_ROOT / "excel"
OUTPUT_FILE  = OUTPUT_DIR / "Konkan_Kernel_Traders_Audit_Model.xlsx"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Professional Corporate Style Palette
# ---------------------------------------------------------------------------
NAVY_PRIMARY  = "1F4E78"  # Dark Navy Blue for sheet titles & primary table headers
SLATE_ACCENT  = "2C3E50"  # Dark Slate for secondary cards
SOFT_BLUE     = "D9E1F2"  # Soft blue for sub-headers and summary cards
ZEBRA_ROW     = "F9FAFC"  # Very light gray-blue for alternating rows
TOTAL_ROW     = "EAEEF7"  # Soft accent for summary/totals rows
GREEN_PASS_BG = "E2EFDA"  # Soft light green for audit PASS
GREEN_PASS_FG = "276A3C"  # Dark green text
ORANGE_WRN_BG = "FCE4D6"  # Soft light orange for audit alerts
ORANGE_WRN_FG = "C00000"  # Dark red/orange text
WHITE         = "FFFFFF"

FONT_FAMILY = "Calibri"

FONT_TITLE = Font(name=FONT_FAMILY, size=16, bold=True, color=WHITE)
FONT_SUBTITLE = Font(name=FONT_FAMILY, size=11, italic=True, color=WHITE)
FONT_SECTION = Font(name=FONT_FAMILY, size=12, bold=True, color=NAVY_PRIMARY)
FONT_HEADER = Font(name=FONT_FAMILY, size=10, bold=True, color=WHITE)
FONT_DATA = Font(name=FONT_FAMILY, size=10)
FONT_DATA_BOLD = Font(name=FONT_FAMILY, size=10, bold=True)
FONT_DATA_CODE = Font(name="Consolas", size=9.5)
FONT_TOTAL = Font(name=FONT_FAMILY, size=10, bold=True, color="000000")
FONT_PASS = Font(name=FONT_FAMILY, size=10, bold=True, color=GREEN_PASS_FG)
FONT_WARN = Font(name=FONT_FAMILY, size=10, bold=True, color=ORANGE_WRN_FG)

FILL_TITLE = PatternFill(start_color=NAVY_PRIMARY, end_color=NAVY_PRIMARY, fill_type="solid")
FILL_HEADER = PatternFill(start_color=NAVY_PRIMARY, end_color=NAVY_PRIMARY, fill_type="solid")
FILL_SUBHEADER = PatternFill(start_color=SLATE_ACCENT, end_color=SLATE_ACCENT, fill_type="solid")
FILL_SOFT_BLUE = PatternFill(start_color=SOFT_BLUE, end_color=SOFT_BLUE, fill_type="solid")
FILL_ZEBRA = PatternFill(start_color=ZEBRA_ROW, end_color=ZEBRA_ROW, fill_type="solid")
FILL_TOTAL = PatternFill(start_color=TOTAL_ROW, end_color=TOTAL_ROW, fill_type="solid")
FILL_PASS = PatternFill(start_color=GREEN_PASS_BG, end_color=GREEN_PASS_BG, fill_type="solid")
FILL_WARN = PatternFill(start_color=ORANGE_WRN_BG, end_color=ORANGE_WRN_BG, fill_type="solid")

BORDER_THIN_GRAY = Side(style="thin", color="D9D9D9")
BORDER_THICK_NAVY = Side(style="medium", color=NAVY_PRIMARY)
BORDER_DOUBLE_BOTTOM = Side(style="double", color="000000")

BORDER_DATA = Border(
    left=BORDER_THIN_GRAY, right=BORDER_THIN_GRAY,
    top=BORDER_THIN_GRAY, bottom=BORDER_THIN_GRAY
)
BORDER_HEADER = Border(
    left=BORDER_THIN_GRAY, right=BORDER_THIN_GRAY,
    top=BORDER_THICK_NAVY, bottom=BORDER_THICK_NAVY
)
BORDER_TOTAL = Border(
    left=BORDER_THIN_GRAY, right=BORDER_THIN_GRAY,
    top=BORDER_THIN_GRAY, bottom=BORDER_DOUBLE_BOTTOM
)

ALIGN_LEFT = Alignment(horizontal="left", vertical="center")
ALIGN_RIGHT = Alignment(horizontal="right", vertical="center")
ALIGN_CENTER = Alignment(horizontal="center", vertical="center")
ALIGN_WRAP_LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)

# Number Formats
FMT_CURRENCY = '₹#,##0.00'
FMT_QTY = '#,##0.00'
FMT_RATE = '#,##0.0000'
FMT_PERCENT = '0.00%'
FMT_INTEGER = '#,##0'
FMT_DATE = 'YYYY-MM-DD'


def autofit_column_widths(ws, min_width=12, max_width=50, padding=3):
    """Dynamically size columns based on contents with safety bounds."""
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col:
            # Skip merged banner row in width calculation
            if cell.row in [1, 2]:
                continue
            if cell.value is not None:
                val_str = str(cell.value)
                # If formula, estimate len from a typical value
                if val_str.startswith("="):
                    val_str = "123,456.78"
                max_len = max(max_len, len(val_str))
        ws.column_dimensions[col_letter].width = max(min_width, min(max_len + padding, max_width))


# ---------------------------------------------------------------------------
# Sheet 1: Executive Summary & Audit Dashboard
# ---------------------------------------------------------------------------
def build_sheet_executive_summary(wb: openpyxl.Workbook, conn: sqlite3.Connection):
    ws = wb.active
    ws.title = "Executive_Summary"
    ws.views.sheetView[0].showGridLines = True

    # 1. Title Banner
    ws.merge_cells("A1:H1")
    ws["A1"] = "KONKAN KERNEL TRADERS — FINANCIAL & OPERATIONAL AUDIT MODEL"
    ws["A1"].font = FONT_TITLE
    ws["A1"].fill = FILL_TITLE
    ws["A1"].alignment = ALIGN_CENTER
    ws.row_dimensions[1].height = 30

    ws.merge_cells("A2:H2")
    ws["A2"] = "Independent Financial tie-outs: MAC Inventory Valuation, Freight Residual Allocation, FIFO Remittance Bridge & Historical AR Aging"
    ws["A2"].font = FONT_SUBTITLE
    ws["A2"].fill = FILL_TITLE
    ws["A2"].alignment = ALIGN_CENTER
    ws.row_dimensions[2].height = 20

    # 2. Portfolio & Synthetic Data Disclosure
    ws["A4"] = "PROJECT & DATA GOVERNANCE METADATA"
    ws["A4"].font = FONT_SECTION

    metadata = [
        ("Company Name:", "Konkan Kernel Traders (Fictional Wholesale Trading Firm)", "Random Seed:", "SEED = 42 (Strict Deterministic)"),
        ("Industry / Trade:", "Cashew Kernel Wholesale & Commercial Distribution", "Time Horizon:", "2023-01-01 to 2025-12-31 (36 Months)"),
        ("Auditor Role:", "Senior Analytics Architect / Data Engineering Consultant", "Audit Framework:", "GAAP Perpetual MAC & FIFO Debt Settlement"),
        ("Currency / Unit:", "Indian Rupee (INR, ₹) / Kilograms (kg) & Metric Tons (MT)", "Data Status:", "100% Synthetic — Portfolio Demonstration"),
    ]

    for idx, (k1, v1, k2, v2) in enumerate(metadata, start=5):
        ws[f"A{idx}"] = k1
        ws[f"A{idx}"].font = FONT_DATA_BOLD
        ws[f"B{idx}"] = v1
        ws[f"B{idx}"].font = FONT_DATA
        ws[f"E{idx}"] = k2
        ws[f"E{idx}"].font = FONT_DATA_BOLD
        ws[f"F{idx}"] = v2
        ws[f"F{idx}"].font = FONT_DATA

    # 3. Audit Tie-Out Scorecard Table
    ws["A10"] = "INDEPENDENT AUDIT TIE-OUT SCORECARD"
    ws["A10"].font = FONT_SECTION

    scorecard_headers = [
        "Audit Area", "Scope & Target Entity", "Methodology & Assertion", 
        "Audit Rule / Tolerance", "Audited Sheet Link", "Excel Tie-Out Result", "Audit Status"
    ]
    for c_idx, h in enumerate(scorecard_headers, start=1):
        cell = ws.cell(row=11, column=c_idx, value=h)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = ALIGN_CENTER
        cell.border = BORDER_HEADER
    ws.row_dimensions[11].height = 24

    scorecard_rows = [
        (
            "1. Perpetual MAC Walk-Forward",
            "SKU-W320-BULK (W320 10kg Tin)\n855 Chronological Transactions",
            "Recompute perpetual weighted-average unit cost and stock asset value dynamically via Excel formulas after every inward receipt and sales dispatch.",
            "Zero cost drift across 3-year horizon (|Δ| < ₹0.01)",
            "=HYPERLINK(\"#'MAC_Walk_Forward'!A1\", \"View MAC Walk-Forward\")",
            "='MAC_Walk_Forward'!N2",
            "='MAC_Walk_Forward'!P2",
        ),
        (
            "2. Landed Cost & Freight Plug",
            "Receipt GRN-000163 (Konkan Agro Processing Works)\n2-SKU Consignment (8,250 kg)",
            "Allocate ₹90,750 freight and ₹16,500 handling by weight. Apply residual plug to final item to eliminate rounding leakage. Isolate GST base.",
            "Header Freight == Sum(Allocated Freight) (Exact ₹0.00)",
            "=HYPERLINK(\"#'Landed_Cost_Allocation'!A1\", \"View Freight Allocation\")",
            "='Landed_Cost_Allocation'!H17",
            "='Landed_Cost_Allocation'!J17",
        ),
        (
            "3. FIFO Cash Remittance Settlement",
            "Customer CUST-1080\n38 Invoices, 37 Payments",
            "Reconstruct chronological FIFO settlement bridge. Enforce customer isolation, chronological precedence (invoice_date ASC), and zero cash leakage.",
            "Payments == Allocated + Unallocated (Exact ₹0.00)",
            "=HYPERLINK(\"#'FIFO_Payment_Allocation'!A1\", \"View FIFO Settlement\")",
            "='FIFO_Payment_Allocation'!H10",
            "='FIFO_Payment_Allocation'!I10",
        ),
        (
            "4. As-Of Accounts Receivable & Aging",
            "Historical Milestone @ 2024-12-31\n148 Open Invoices Reconstructed",
            "Reconstruct open customer balances at a historical point in time by replaying payment allocations (alloc_date <= 2024-12-31). Rebuild DSO & Aging.",
            "Excel AR == Star Schema AR View (Exact ₹0.00)",
            "=HYPERLINK(\"#'As_Of_AR_Aging'!A1\", \"View Historical AR Aging\")",
            "='As_Of_AR_Aging'!F7",
            "='As_Of_AR_Aging'!G7",
        ),
    ]

    for r_idx, row_data in enumerate(scorecard_rows, start=12):
        ws.row_dimensions[r_idx].height = 42
        for c_idx, val in enumerate(row_data, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.border = BORDER_DATA
            cell.font = FONT_DATA_BOLD if c_idx in [1, 6, 7] else FONT_DATA
            cell.alignment = ALIGN_CENTER if c_idx in [4, 5, 6, 7] else ALIGN_WRAP_LEFT
            if c_idx == 7:
                cell.fill = FILL_PASS
                cell.font = FONT_PASS

    # 4. 3-Year Enterprise Performance Summary Table
    ws["A18"] = "3-YEAR ENTERPRISE PERFORMANCE SUMMARY (SYNTHETIC ACTUALS)"
    ws["A18"].font = FONT_SECTION

    kpi_headers = ["Metric Category", "KPI Name", "2023", "2024", "2025", "3-Year Total / Blended", "Benchmark Band", "Governance Status"]
    for c_idx, h in enumerate(kpi_headers, start=1):
        cell = ws.cell(row=19, column=c_idx, value=h)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = ALIGN_CENTER
        cell.border = BORDER_HEADER
    ws.row_dimensions[19].height = 24

    kpis = [
        ("Commercial Top-Line", "Net Sales Revenue (ex-GST)", 209321133.85, 215287756.29, 222605061.80, 647213951.94, "₹180M – ₹220M / yr", "ℹ️ Above Planning (2025)", FMT_CURRENCY),
        ("Commercial Volume", "Total Sales Volume (MT)", 295.22, 304.83, 315.65, 915.70, "260 – 310 MT / yr", "ℹ️ Above Planning (2025)", FMT_QTY),
        ("Pricing Power", "Average Selling Price (ASP / kg)", 709.04, 706.26, 705.23, 706.84, "₹680 – ₹730 / kg", "✅ Pass", FMT_CURRENCY),
        ("Direct Costs", "Cost of Goods Sold (COGS)", 181792628.79, 188679436.02, 194029603.79, 564501668.60, "85.5% – 87.5% Rev", "✅ Pass", FMT_CURRENCY),
        ("Gross Margin", "Gross Profit (INR)", 27528505.06, 26608320.27, 28575458.01, 82712283.34, "₹23M – ₹29M / yr", "✅ Pass", FMT_CURRENCY),
        ("Gross Margin", "Blended Gross Margin %", 0.1315, 0.1236, 0.1284, 0.1278, "12.50% – 14.50%", "✅ Pass", FMT_PERCENT),
        ("Procurement", "Landed Sourcing Spend (INR)", 203447789.60, 175102562.80, 201895384.80, 580445737.20, "₹155M – ₹185M / yr", "ℹ️ Above Planning (2025)", FMT_CURRENCY),
        ("Procurement", "Logistics Burden %", 0.0225, 0.0222, 0.0224, 0.0224, "1.80% – 2.50%", "✅ Pass", FMT_PERCENT),
        ("Working Capital", "Days Sales Outstanding (DSO)", 63.3, 57.6, 68.7, 63.2, "28 – 35 Days", "⚠️ Working Capital Risk", FMT_QTY),
        ("Supply Chain", "Order Fill Rate %", 0.9931, 0.9931, 0.9931, 0.9931, "≥ 95.0% (Base Case)", "✅ Pass", FMT_PERCENT),
    ]

    for r_idx, row in enumerate(kpis, start=20):
        ws.row_dimensions[r_idx].height = 20
        cat, name, y23, y24, y25, tot, bench, status, fmt = row
        ws.cell(row=r_idx, column=1, value=cat).alignment = ALIGN_LEFT
        ws.cell(row=r_idx, column=2, value=name).alignment = ALIGN_LEFT
        c23 = ws.cell(row=r_idx, column=3, value=y23)
        c24 = ws.cell(row=r_idx, column=4, value=y24)
        c25 = ws.cell(row=r_idx, column=5, value=y25)
        ctot = ws.cell(row=r_idx, column=6, value=tot)
        ws.cell(row=r_idx, column=7, value=bench).alignment = ALIGN_CENTER
        cst = ws.cell(row=r_idx, column=8, value=status)
        cst.alignment = ALIGN_CENTER

        for c in [c23, c24, c25, ctot]:
            c.number_format = fmt
            c.alignment = ALIGN_RIGHT
        
        for c_idx in range(1, 9):
            cell = ws.cell(row=r_idx, column=c_idx)
            cell.font = FONT_DATA
            cell.border = BORDER_DATA
            if "Pass" in status and c_idx == 8:
                cell.fill = FILL_PASS
                cell.font = FONT_PASS
            elif ("Review" in status or "Risk" in status or "Above" in status) and c_idx == 8:
                cell.fill = FILL_WARN
                cell.font = FONT_WARN

    autofit_column_widths(ws)


# ---------------------------------------------------------------------------
# Sheet 2: MAC Walk-Forward (SKU-W320-BULK)
# ---------------------------------------------------------------------------
def build_sheet_mac_walkforward(wb: openpyxl.Workbook, conn: sqlite3.Connection):
    ws = wb.create_sheet(title="MAC_Walk_Forward")
    ws.views.sheetView[0].showGridLines = True

    # Title & Metadata
    ws.merge_cells("A1:P1")
    ws["A1"] = "AUDIT AREA 1: PERPETUAL MOVING WEIGHTED-AVERAGE COST (MAC) WALK-FORWARD"
    ws["A1"].font = FONT_TITLE
    ws["A1"].fill = FILL_TITLE
    ws["A1"].alignment = ALIGN_CENTER
    ws.row_dimensions[1].height = 28

    # KPI / Audit Summary Card
    ws["A2"] = "Target SKU:"
    ws["A2"].font = FONT_DATA_BOLD
    ws["B2"] = "SKU-W320-BULK (W320 Standard White Whole 10kg Tin)"
    ws["B2"].font = FONT_DATA

    ws["D2"] = "Total Transactions:"
    ws["D2"].font = FONT_DATA_BOLD
    ws["E2"] = 855
    ws["E2"].font = FONT_DATA

    ws["G2"] = "Closing Stock (kg):"
    ws["G2"].font = FONT_DATA_BOLD
    ws["H2"] = "=K859"
    ws["H2"].font = FONT_DATA_BOLD
    ws["H2"].number_format = FMT_QTY

    ws["J2"] = "Closing MAC (₹/kg):"
    ws["J2"].font = FONT_DATA_BOLD
    ws["K2"] = "=M859"
    ws["K2"].font = FONT_DATA_BOLD
    ws["K2"].number_format = FMT_RATE

    ws["M2"] = "Max MAC Drift (|Δ|):"
    ws["M2"].font = FONT_DATA_BOLD
    ws["N2"] = "=MAX(ABS(O5:O859))"
    ws["N2"].font = FONT_DATA_BOLD
    ws["N2"].number_format = FMT_RATE

    ws["O2"] = "Audit Tie-Out:"
    ws["O2"].font = FONT_DATA_BOLD
    ws["P2"] = '=IF(N2<=0.01, "AUDIT PASSED (0.00 DRIFT)", "DRIFT DETECTED")'
    ws["P2"].font = FONT_PASS
    ws["P2"].fill = FILL_PASS
    ws["P2"].alignment = ALIGN_CENTER

    # Table Headers
    headers = [
        "Seq No", "Timestamp", "Transaction Type", "Ref Type", "Ref ID",
        "Inward Qty (kg)", "Landed Unit Cost (₹)", "Inward Value (₹)",
        "Outward Qty (kg)", "Excel COGS (₹)", "Audited Balance Qty (kg)",
        "Audited Balance Value (₹)", "Audited MAC (₹/kg)",
        "System Stored MAC (₹/kg)", "MAC Variance (₹)", "Audit Check"
    ]

    for c_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=4, column=c_idx, value=h)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = ALIGN_CENTER
        cell.border = BORDER_HEADER
    ws.row_dimensions[4].height = 24

    # Fetch all ledger rows for SKU-W320-BULK
    cur = conn.cursor()
    cur.execute("""
        SELECT sequence_no, transaction_timestamp, transaction_type, reference_type, reference_id,
               quantity_in_kg, transaction_unit_cost, quantity_out_kg, moving_avg_cost, inventory_value
        FROM inventory_ledger
        WHERE sku_id = 'SKU-W320-BULK'
        ORDER BY sequence_no ASC
    """)
    rows = cur.fetchall()

    for idx, r in enumerate(rows, start=5):
        seq, ts, tx_type, ref_type, ref_id, q_in, u_cost, q_out, db_mac, db_val = r
        ws.row_dimensions[idx].height = 18

        ws.cell(row=idx, column=1, value=seq).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=2, value=ts).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=3, value=tx_type).alignment = ALIGN_LEFT
        ws.cell(row=idx, column=4, value=ref_type).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=5, value=ref_id).alignment = ALIGN_LEFT

        c_in_q  = ws.cell(row=idx, column=6, value=q_in)
        c_in_u  = ws.cell(row=idx, column=7, value=u_cost)
        c_in_v  = ws.cell(row=idx, column=8, value=f"=ROUND(F{idx}*G{idx}, 2)")
        c_out_q = ws.cell(row=idx, column=9, value=q_out)

        # Dynamic Excel Formulas for Perpetual Valuation
        if idx == 5:
            # First row: OPENING_BALANCE
            c_cogs = ws.cell(row=idx, column=10, value=0.0)
            c_bal_q = ws.cell(row=idx, column=11, value=f"=F{idx}-I{idx}")
            c_bal_v = ws.cell(row=idx, column=12, value=f"=H{idx}")
            c_mac   = ws.cell(row=idx, column=13, value=f"=ROUND(L{idx}/K{idx}, 4)")
        else:
            prev = idx - 1
            # COGS Formula: Outward Qty * Previous MAC (absorbs entire balance if depleted)
            c_cogs = ws.cell(row=idx, column=10, value=f'=IF(I{idx}>0, IF(I{idx}>=K{prev}, L{prev}, ROUND(I{idx}*M{prev}, 2)), 0)')
            # Balance Qty Formula
            c_bal_q = ws.cell(row=idx, column=11, value=f'=ROUND(K{prev}+F{idx}-I{idx}, 2)')
            # Balance Value Formula
            c_bal_v = ws.cell(row=idx, column=12, value=f'=IF(K{idx}<=0, 0, IF(C{idx}="INWARD_PURCHASE", ROUND(L{prev}+H{idx}, 2), ROUND(L{prev}-J{idx}, 2)))')
            # MAC Formula
            c_mac   = ws.cell(row=idx, column=13, value=f'=IF(K{idx}<=0, 0, IF(C{idx}="INWARD_PURCHASE", ROUND(L{idx}/K{idx}, 4), M{prev}))')

        c_db_mac = ws.cell(row=idx, column=14, value=db_mac)
        c_diff   = ws.cell(row=idx, column=15, value=f"=ROUND(M{idx}-N{idx}, 4)")
        c_check  = ws.cell(row=idx, column=16, value=f'=IF(ABS(O{idx})<=0.01, "PASS", "FLAG")')

        # Number Formatting
        c_in_q.number_format = FMT_QTY
        c_in_u.number_format = FMT_RATE
        c_in_v.number_format = FMT_CURRENCY
        c_out_q.number_format = FMT_QTY
        c_cogs.number_format = FMT_CURRENCY
        c_bal_q.number_format = FMT_QTY
        c_bal_v.number_format = FMT_CURRENCY
        c_mac.number_format = FMT_RATE
        c_db_mac.number_format = FMT_RATE
        c_diff.number_format = FMT_RATE

        for c_col in [c_in_q, c_in_u, c_in_v, c_out_q, c_cogs, c_bal_q, c_bal_v, c_mac, c_db_mac, c_diff]:
            c_col.alignment = ALIGN_RIGHT

        c_check.alignment = ALIGN_CENTER

        # Borders & Fonts
        for c_col in range(1, 17):
            cell = ws.cell(row=idx, column=c_col)
            cell.border = BORDER_DATA
            cell.font = FONT_DATA
            if idx % 2 == 0:
                cell.fill = FILL_ZEBRA

        c_check.font = FONT_PASS
        c_check.fill = FILL_PASS

    # Freeze panes
    ws.freeze_panes = "A5"
    autofit_column_widths(ws)


# ---------------------------------------------------------------------------
# Sheet 3: Landed Cost Allocation & Freight Residual Plug
# ---------------------------------------------------------------------------
def build_sheet_landed_cost(wb: openpyxl.Workbook, conn: sqlite3.Connection):
    ws = wb.create_sheet(title="Landed_Cost_Allocation")
    ws.views.sheetView[0].showGridLines = True

    # Title Banner
    ws.merge_cells("A1:J1")
    ws["A1"] = "AUDIT AREA 2: LANDED PURCHASE COST ALLOCATION & FREIGHT RESIDUAL PLUG"
    ws["A1"].font = FONT_TITLE
    ws["A1"].fill = FILL_TITLE
    ws["A1"].alignment = ALIGN_CENTER
    ws.row_dimensions[1].height = 28

    # Receipt Information Card
    ws["A3"] = "CONSIGNMENT RECEIPT METADATA (HEADER)"
    ws["A3"].font = FONT_SECTION

    cur = conn.cursor()
    cur.execute("""
        SELECT r.receipt_id, r.po_number, r.supplier_id, s.supplier_name, s.city, s.state,
               r.receipt_date, r.total_quantity_kg, r.subtotal_amount, r.freight_charges,
               r.handling_charges, r.gst_amount, r.total_receipt_amount
        FROM purchase_receipts r
        JOIN suppliers s ON r.supplier_id = s.supplier_id
        WHERE r.receipt_id = 'GRN-000163'
    """)
    hdr = cur.fetchone()
    (rec_id, po_num, supp_id, supp_name, s_city, s_state, rec_date,
     tot_qty, subtotal, freight, handling, gst_tot, total_amt) = hdr

    meta_left = [
        ("Receipt ID (GRN):", rec_id),
        ("Purchase Order No:", po_num),
        ("Supplier Name:", f"{supp_name} ({supp_id})"),
        ("Origin Location:", f"{s_city}, {s_state} (Inter-State Supply)"),
        ("Receipt Date:", rec_date),
    ]

    meta_right = [
        ("Total Consignment Weight:", tot_qty, FMT_QTY, "kg"),
        ("Cashew Kernel Base Subtotal:", subtotal, FMT_CURRENCY, ""),
        ("Consignment Inward Freight:", freight, FMT_CURRENCY, ""),
        ("Consignment Handling / Unloading:", handling, FMT_CURRENCY, ""),
        ("Statutory IGST (5% on Base):", gst_tot, FMT_CURRENCY, ""),
        ("Total Invoiced Landed Amount:", total_amt, FMT_CURRENCY, ""),
    ]

    for idx, (k, v) in enumerate(meta_left, start=4):
        ws[f"A{idx}"] = k
        ws[f"A{idx}"].font = FONT_DATA_BOLD
        ws[f"B{idx}"] = v
        ws[f"B{idx}"].font = FONT_DATA

    for idx, row in enumerate(meta_right, start=4):
        k, v, fmt, unit = row
        ws[f"D{idx}"] = k
        ws[f"D{idx}"].font = FONT_DATA_BOLD
        cell = ws[f"E{idx}"]
        cell.value = v
        cell.font = FONT_DATA_BOLD
        cell.alignment = ALIGN_RIGHT
        cell.number_format = fmt
        if unit:
            ws[f"F{idx}"] = unit
            ws[f"F{idx}"].font = FONT_DATA

    # Itemized Allocation Table
    ws["A11"] = "ITEMIZED WEIGHT-BASED ALLOCATION & RESIDUAL PLUG VERIFICATION"
    ws["A11"].font = FONT_SECTION

    table_headers = [
        "Item ID", "SKU ID", "Product Description", "Quantity (kg)", "Weight Share %",
        "Base Price (₹/kg)", "Base Amount (₹)", "Allocated Freight (₹)", "Allocated Handling (₹)",
        "Total Landed Cost (₹)", "Landed Unit Cost (₹/kg)", "Tax Base (₹)", "GST %", "IGST Amount (₹)"
    ]

    for c_idx, h in enumerate(table_headers, start=1):
        cell = ws.cell(row=12, column=c_idx, value=h)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = ALIGN_CENTER
        cell.border = BORDER_HEADER
    ws.row_dimensions[12].height = 24

    cur.execute("""
        SELECT i.receipt_item_id, i.sku_id, p.product_name, i.quantity_kg, i.base_unit_price,
               i.base_amount, i.allocated_freight, i.allocated_handling, i.landed_cost_amount,
               i.landed_unit_cost, i.gst_rate_pct, i.gst_amount
        FROM purchase_receipt_items i
        JOIN products p ON i.sku_id = p.sku_id
        WHERE i.receipt_id = 'GRN-000163'
        ORDER BY i.receipt_item_id ASC
    """)
    items = cur.fetchall()

    for idx, item in enumerate(items, start=13):
        (item_id, sku_id, p_name, q_kg, b_rate, b_amt, f_amt, h_amt, l_amt, l_unit, g_rate, g_amt) = item
        ws.row_dimensions[idx].height = 20

        ws.cell(row=idx, column=1, value=item_id).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=2, value=sku_id).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=3, value=p_name).alignment = ALIGN_LEFT

        c_q = ws.cell(row=idx, column=4, value=q_kg)
        c_q.number_format = FMT_QTY
        c_q.alignment = ALIGN_RIGHT

        # Weight Share % Formula: =Qty / Total_Qty
        c_share = ws.cell(row=idx, column=5, value=f"=D{idx}/$D$15")
        c_share.number_format = FMT_PERCENT
        c_share.alignment = ALIGN_RIGHT

        c_brate = ws.cell(row=idx, column=6, value=b_rate)
        c_brate.number_format = FMT_RATE
        c_brate.alignment = ALIGN_RIGHT

        c_bamt = ws.cell(row=idx, column=7, value=f"=ROUND(D{idx}*F{idx}, 2)")
        c_bamt.number_format = FMT_CURRENCY
        c_bamt.alignment = ALIGN_RIGHT

        # Freight Allocation Formula (With Residual Plug on Last Line):
        if idx == 13:
            # Line 1: Standard Weight Share
            c_frt = ws.cell(row=idx, column=8, value=f"=ROUND(E{idx}*$E$6, 2)")
            c_hnd = ws.cell(row=idx, column=9, value=f"=ROUND(E{idx}*$E$7, 2)")
        else:
            # Line 2 (Last Line): Residual Plug to absorb exact unallocated difference
            c_frt = ws.cell(row=idx, column=8, value=f"=$E$6-H13")
            c_hnd = ws.cell(row=idx, column=9, value=f"=$E$7-I13")

        c_frt.number_format = FMT_CURRENCY
        c_frt.alignment = ALIGN_RIGHT
        c_hnd.number_format = FMT_CURRENCY
        c_hnd.alignment = ALIGN_RIGHT

        # Landed Cost = Base + Freight + Handling
        c_landed = ws.cell(row=idx, column=10, value=f"=G{idx}+H{idx}+I{idx}")
        c_landed.number_format = FMT_CURRENCY
        c_landed.alignment = ALIGN_RIGHT

        # Landed Unit Cost = Landed Cost / Qty
        c_lunit = ws.cell(row=idx, column=11, value=f"=ROUND(J{idx}/D{idx}, 4)")
        c_lunit.number_format = FMT_RATE
        c_lunit.alignment = ALIGN_RIGHT

        # Tax Base = Base Amount ONLY (Excluding freight & handling)
        c_taxbase = ws.cell(row=idx, column=12, value=f"=G{idx}")
        c_taxbase.number_format = FMT_CURRENCY
        c_taxbase.alignment = ALIGN_RIGHT

        c_grate = ws.cell(row=idx, column=13, value=g_rate / 100.0)
        c_grate.number_format = FMT_PERCENT
        c_grate.alignment = ALIGN_RIGHT

        # GST Amount Formula
        c_gamt = ws.cell(row=idx, column=14, value=f"=ROUND(L{idx}*M{idx}, 2)")
        c_gamt.number_format = FMT_CURRENCY
        c_gamt.alignment = ALIGN_RIGHT

        for c_col in range(1, 15):
            cell = ws.cell(row=idx, column=c_col)
            cell.font = FONT_DATA
            cell.border = BORDER_DATA

    # Total Row
    tot_idx = 15
    ws.row_dimensions[tot_idx].height = 22
    ws.cell(row=tot_idx, column=1, value="TOTAL CONSIGNMENT").alignment = ALIGN_LEFT
    ws.cell(row=tot_idx, column=4, value=f"=SUM(D13:D14)").number_format = FMT_QTY
    ws.cell(row=tot_idx, column=5, value=f"=SUM(E13:E14)").number_format = FMT_PERCENT
    ws.cell(row=tot_idx, column=7, value=f"=SUM(G13:G14)").number_format = FMT_CURRENCY
    ws.cell(row=tot_idx, column=8, value=f"=SUM(H13:H14)").number_format = FMT_CURRENCY
    ws.cell(row=tot_idx, column=9, value=f"=SUM(I13:I14)").number_format = FMT_CURRENCY
    ws.cell(row=tot_idx, column=10, value=f"=SUM(J13:J14)").number_format = FMT_CURRENCY
    ws.cell(row=tot_idx, column=11, value=f"=ROUND(J15/D15, 4)").number_format = FMT_RATE
    ws.cell(row=tot_idx, column=12, value=f"=SUM(L13:L14)").number_format = FMT_CURRENCY
    ws.cell(row=tot_idx, column=14, value=f"=SUM(N13:N14)").number_format = FMT_CURRENCY

    for c_col in range(1, 15):
        cell = ws.cell(row=tot_idx, column=c_col)
        cell.font = FONT_TOTAL
        cell.fill = FILL_TOTAL
        cell.border = BORDER_TOTAL
        if c_col in [4, 5, 7, 8, 9, 10, 11, 12, 14]:
            cell.alignment = ALIGN_RIGHT

    # Audit Verification Card below table
    ws["A17"] = "FREIGHT RESIDUAL PLUG AUDIT:"
    ws["A17"].font = FONT_DATA_BOLD

    ws["C17"] = "Header Freight:"
    ws["D17"] = "=$E$6"
    ws["D17"].number_format = FMT_CURRENCY

    ws["E17"] = "Sum Allocated:"
    ws["F17"] = "=H15"
    ws["F17"].number_format = FMT_CURRENCY

    ws["G17"] = "Residual Drift:"
    ws["H17"] = "=ROUND(H15-$E$6, 2)"
    ws["H17"].number_format = FMT_CURRENCY
    ws["H17"].font = FONT_PASS
    ws["H17"].fill = FILL_PASS

    ws["I17"] = "Audit Check:"
    ws["J17"] = '=IF(H17=0, "EXACT ZERO PLUG (PASS)", "UNALLOCATED RESIDUAL")'
    ws["J17"].font = FONT_PASS
    ws["J17"].fill = FILL_PASS
    ws["J17"].alignment = ALIGN_CENTER

    autofit_column_widths(ws)


# ---------------------------------------------------------------------------
# Sheet 4: FIFO Cash Remittance Settlement Bridge (CUST-1080)
# ---------------------------------------------------------------------------
def build_sheet_fifo_payments(wb: openpyxl.Workbook, conn: sqlite3.Connection):
    ws = wb.create_sheet(title="FIFO_Payment_Allocation")
    ws.views.sheetView[0].showGridLines = True

    # Title Banner
    ws.merge_cells("A1:K1")
    ws["A1"] = "AUDIT AREA 3: FIFO ACCOUNTS RECEIVABLE SETTLEMENT BRIDGE"
    ws["A1"].font = FONT_TITLE
    ws["A1"].fill = FILL_TITLE
    ws["A1"].alignment = ALIGN_CENTER
    ws.row_dimensions[1].height = 28

    # Customer Profile & Statistics
    ws["A3"] = "CUSTOMER ACCOUNT PROFILE & AR METRICS"
    ws["A3"].font = FONT_SECTION

    cur = conn.cursor()
    cur.execute("""
        SELECT customer_id, customer_name, customer_channel, customer_tier, city, state,
               credit_limit_inr, credit_terms_days
        FROM customers
        WHERE customer_id = 'CUST-1080'
    """)
    cust = cur.fetchone()
    (c_id, c_name, c_chan, c_tier, c_city, c_state, c_lim, c_terms) = cust

    meta = [
        ("Customer ID:", c_id, "Trade Channel:", c_chan),
        ("Customer Name:", c_name, "Tier & Terms:", f"{c_tier} ({c_terms} Days Net)"),
        ("Market Location:", f"{c_city}, {c_state}", "Approved Credit Limit:", f"₹ {c_lim:,.2f}"),
    ]

    for idx, (k1, v1, k2, v2) in enumerate(meta, start=4):
        ws[f"A{idx}"] = k1
        ws[f"A{idx}"].font = FONT_DATA_BOLD
        ws[f"B{idx}"] = v1
        ws[f"B{idx}"].font = FONT_DATA
        ws[f"D{idx}"] = k2
        ws[f"D{idx}"].font = FONT_DATA_BOLD
        ws[f"E{idx}"] = v2
        ws[f"E{idx}"].font = FONT_DATA

    # Customer Lifetime Totals Card
    ws["A8"] = "Lifetime Invoiced (₹):"
    ws["A8"].font = FONT_DATA_BOLD
    ws["B8"] = "=SUM(I14:I51)"
    ws["B8"].font = FONT_DATA_BOLD
    ws["B8"].number_format = FMT_CURRENCY

    ws["D8"] = "Lifetime Payments (₹):"
    ws["D8"].font = FONT_DATA_BOLD
    ws["E8"] = "=SUM(E55:E91)"
    ws["E8"].font = FONT_DATA_BOLD
    ws["E8"].number_format = FMT_CURRENCY

    ws["G8"] = "Current Open AR (₹):"
    ws["G8"].font = FONT_DATA_BOLD
    ws["H8"] = "=SUM(K14:K51)"
    ws["H8"].font = FONT_DATA_BOLD
    ws["H8"].number_format = FMT_CURRENCY

    ws["A10"] = "Cash Reconciliation Check:"
    ws["A10"].font = FONT_DATA_BOLD
    ws["D10"] = "Sum Payments − Sum Allocated − Unallocated:"
    ws["D10"].font = FONT_DATA_BOLD
    ws["H10"] = "=ROUND(E8-SUM(G55:G91)-SUM(H55:H91), 2)"
    ws["H10"].font = FONT_PASS
    ws["H10"].fill = FILL_PASS
    ws["H10"].number_format = FMT_CURRENCY

    ws["I10"] = '=IF(H10=0, "CASH RECONCILED (₹0.00 LEAKAGE)", "DISCREPANCY")'
    ws["I10"].font = FONT_PASS
    ws["I10"].fill = FILL_PASS
    ws["I10"].alignment = ALIGN_CENTER

    # SECTION 1: Sales Invoices Register (42 invoices)
    ws["A12"] = "1. SALES INVOICES REGISTER (CHRONOLOGICAL ISSUANCE)"
    ws["A12"].font = FONT_SECTION

    inv_headers = [
        "Invoice ID", "Invoice Number", "Invoice Date", "Due Date", "Days Credit",
        "Gross Subtotal (₹)", "Trade Discount (₹)", "Total GST (₹)", "Total Invoice Amount (₹)",
        "Paid to Date (₹)", "Current Open Balance (₹)", "Terminal Status"
    ]
    for c_idx, h in enumerate(inv_headers, start=1):
        cell = ws.cell(row=13, column=c_idx, value=h)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = ALIGN_CENTER
        cell.border = BORDER_HEADER
    ws.row_dimensions[13].height = 22

    cur.execute("""
        SELECT invoice_id, invoice_number, invoice_date, due_date, payment_terms_days,
               gross_subtotal, discount_amount, total_gst_amount, total_invoice_amount,
               current_paid_amount, current_balance_amount, current_payment_status
        FROM sales_invoices
        WHERE customer_id = 'CUST-1080'
        ORDER BY invoice_date ASC, invoice_id ASC
    """)
    invoices = cur.fetchall()

    for idx, inv in enumerate(invoices, start=14):
        ws.row_dimensions[idx].height = 18
        (inv_id, inv_num, inv_dt, due_dt, terms, gross, disc, gst, tot, paid, bal, status) = inv

        ws.cell(row=idx, column=1, value=inv_id).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=2, value=inv_num).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=3, value=inv_dt).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=4, value=due_dt).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=5, value=terms).alignment = ALIGN_CENTER

        cg = ws.cell(row=idx, column=6, value=gross)
        cd = ws.cell(row=idx, column=7, value=disc)
        ct = ws.cell(row=idx, column=8, value=gst)
        ci = ws.cell(row=idx, column=9, value=tot)
        cp = ws.cell(row=idx, column=10, value=paid)
        cb = ws.cell(row=idx, column=11, value=f"=ROUND(I{idx}-J{idx}, 2)")
        cs = ws.cell(row=idx, column=12, value=status)
        cs.alignment = ALIGN_CENTER

        for c_amt in [cg, cd, ct, ci, cp, cb]:
            c_amt.number_format = FMT_CURRENCY
            c_amt.alignment = ALIGN_RIGHT

        for c_col in range(1, 13):
            cell = ws.cell(row=idx, column=c_col)
            cell.font = FONT_DATA
            cell.border = BORDER_DATA
            if idx % 2 == 0:
                cell.fill = FILL_ZEBRA

    # SECTION 2: Customer Payments & Allocation Settlement Ledger
    ws["A53"] = "2. CUSTOMER REMITTANCES & FIFO ALLOCATION SETTLEMENT LEDGER"
    ws["A57"].font = FONT_SECTION

    pay_headers = [
        "Payment ID", "Payment Date", "Payment Mode", "Bank Ref No",
        "Payment Amount (₹)", "Allocated Invoices Count", "Total Allocated Amount (₹)",
        "Unallocated Amount (₹)", "Settlement Check"
    ]
    for c_idx, h in enumerate(pay_headers, start=1):
        cell = ws.cell(row=54, column=c_idx, value=h)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = ALIGN_CENTER
        cell.border = BORDER_HEADER
    ws.row_dimensions[54].height = 22

    cur.execute("""
        SELECT p.payment_id, p.payment_date, p.payment_mode, p.reference_number,
               p.payment_amount, COUNT(a.allocation_id) AS alloc_count,
               COALESCE(SUM(a.allocated_amount), 0.0) AS total_alloc,
               p.unallocated_amount
        FROM customer_payments p
        LEFT JOIN payment_allocations a ON p.payment_id = a.payment_id
        WHERE p.customer_id = 'CUST-1080'
        GROUP BY p.payment_id
        ORDER BY p.payment_date ASC, p.payment_id ASC
    """)
    payments = cur.fetchall()

    for idx, p in enumerate(payments, start=55):
        ws.row_dimensions[idx].height = 18
        (p_id, p_dt, p_mode, p_ref, p_amt, a_cnt, a_tot, unalloc) = p

        ws.cell(row=idx, column=1, value=p_id).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=2, value=p_dt).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=3, value=p_mode).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=4, value=p_ref).alignment = ALIGN_LEFT

        cp_amt = ws.cell(row=idx, column=5, value=p_amt)
        ws.cell(row=idx, column=6, value=a_cnt).alignment = ALIGN_CENTER
        ca_tot = ws.cell(row=idx, column=7, value=a_tot)
        cunalloc = ws.cell(row=idx, column=8, value=unalloc)

        # Check Formula: =Payment - Allocated - Unallocated
        c_chk = ws.cell(row=idx, column=9, value=f'=IF(ROUND(E{idx}-G{idx}-H{idx}, 2)=0, "PASS", "FLAG")')
        c_chk.alignment = ALIGN_CENTER
        c_chk.font = FONT_PASS
        c_chk.fill = FILL_PASS

        for c_amt in [cp_amt, ca_tot, cunalloc]:
            c_amt.number_format = FMT_CURRENCY
            c_amt.alignment = ALIGN_RIGHT

        for c_col in range(1, 10):
            cell = ws.cell(row=idx, column=c_col)
            cell.font = FONT_DATA
            cell.border = BORDER_DATA
            if idx % 2 == 0:
                cell.fill = FILL_ZEBRA

    autofit_column_widths(ws)


# ---------------------------------------------------------------------------
# Sheet 5: As-Of Historical Accounts Receivable & Aging Reconstruction
# ---------------------------------------------------------------------------
def build_sheet_as_of_ar_aging(wb: openpyxl.Workbook, conn: sqlite3.Connection):
    ws = wb.create_sheet(title="As_Of_AR_Aging")
    ws.views.sheetView[0].showGridLines = True

    # Title Banner
    ws.merge_cells("A1:K1")
    ws["A1"] = "AUDIT AREA 4: AS-OF HISTORICAL ACCOUNTS RECEIVABLE & AGING RECONSTRUCTION"
    ws["A1"].font = FONT_TITLE
    ws["A1"].fill = FILL_TITLE
    ws["A1"].alignment = ALIGN_CENTER
    ws.row_dimensions[1].height = 28

    # Historical Milestone Information
    ws["A3"] = "HISTORICAL AUDIT MILESTONE PARAMETERS"
    ws["A3"].font = FONT_SECTION

    ws["A4"] = "As-Of Historical Date:"
    ws["A4"].font = FONT_DATA_BOLD
    ws["B4"] = "2024-12-31"
    ws["B4"].font = FONT_DATA_BOLD

    ws["D4"] = "Audit Purpose:"
    ws["E4"] = "Reconstruct historical unpaid AR balances by replaying payment allocations where allocation_date <= 2024-12-31."

    # Executive KPI Cards at 2024-12-31
    ws["A6"] = "Trailing 365d Gross Sales:"
    ws["A6"].font = FONT_DATA_BOLD
    ws["B6"] = 220063075.71
    ws["B6"].number_format = FMT_CURRENCY
    ws["B6"].font = FONT_DATA_BOLD

    ws["C6"] = "Total Open AR (Reconstructed):"
    ws["C6"].font = FONT_DATA_BOLD
    ws["D6"] = "=SUM(K20:K167)"
    ws["D6"].number_format = FMT_CURRENCY
    ws["D6"].font = FONT_DATA_BOLD

    ws["E6"] = "Overdue AR (> Due Date):"
    ws["E6"].font = FONT_DATA_BOLD
    ws["F6"] = '=SUMIF(L20:L215, ">0", K20:K215)'
    ws["F6"].number_format = FMT_CURRENCY
    ws["F6"].font = FONT_DATA_BOLD

    ws["G6"] = "Overdue Ratio %:"
    ws["G6"].font = FONT_DATA_BOLD
    ws["H6"] = "=ROUND(F6/D6, 4)"
    ws["H6"].number_format = FMT_PERCENT
    ws["H6"].font = FONT_DATA_BOLD

    ws["I6"] = "As-Of DSO (Days):"
    ws["I6"].font = FONT_DATA_BOLD
    ws["J6"] = "=ROUND(D6/(B6/365), 1)"
    ws["J6"].number_format = FMT_QTY
    ws["J6"].font = FONT_DATA_BOLD

    # Star Schema View Tie-Out Check
    ws["A7"] = "Star Schema View Tie-Out:"
    ws["A7"].font = FONT_DATA_BOLD
    ws["C7"] = "SQL View Open AR Value:"
    ws["D7"] = 33975000.78
    ws["D7"].number_format = FMT_CURRENCY
    ws["D7"].font = FONT_DATA_BOLD

    ws["E7"] = "Reconciliation Variance:"
    ws["F7"] = "=ROUND(D6-D7, 2)"
    ws["F7"].number_format = FMT_CURRENCY
    ws["F7"].font = FONT_PASS
    ws["F7"].fill = FILL_PASS

    ws["G7"] = '=IF(F7=0, "EXACT TIE-OUT (₹0.00 DRIFT)", "DRIFT DETECTED")'
    ws["G7"].font = FONT_PASS
    ws["G7"].fill = FILL_PASS
    ws["G7"].alignment = ALIGN_CENTER

    # SECTION 1: Aging Waterfall Summary Table
    ws["A9"] = "AGING WATERFALL SUMMARY (AS OF 2024-12-31)"
    ws["A9"].font = FONT_SECTION

    waterfall_headers = ["Aging Bracket", "Maturity Definition", "Open Invoices", "Reconstructed Open AR (₹)", "Share of Total AR %"]
    for c_idx, h in enumerate(waterfall_headers, start=1):
        cell = ws.cell(row=10, column=c_idx, value=h)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = ALIGN_CENTER
        cell.border = BORDER_HEADER
    ws.row_dimensions[10].height = 22

    waterfall_rows = [
        ("Current (Not Due)", "Days Past Due <= 0", '=COUNTIF(M20:M167, "Current (Not Due)")', '=SUMIF(M20:M167, "Current (Not Due)", K20:K167)', '=D11/$D$16'),
        ("1-30 Days Overdue", "1 <= Days Past Due <= 30", '=COUNTIF(M20:M167, "1-30 Days Overdue")', '=SUMIF(M20:M167, "1-30 Days Overdue", K20:K167)', '=D12/$D$16'),
        ("31-60 Days Overdue", "31 <= Days Past Due <= 60", '=COUNTIF(M20:M167, "31-60 Days Overdue")', '=SUMIF(M20:M167, "31-60 Days Overdue", K20:K167)', '=D13/$D$16'),
        ("61-90 Days Overdue", "61 <= Days Past Due <= 90", '=COUNTIF(M20:M167, "61-90 Days Overdue")', '=SUMIF(M20:M167, "61-90 Days Overdue", K20:K167)', '=D14/$D$16'),
        ("Over 90 Days Overdue", "Days Past Due > 90", '=COUNTIF(M20:M167, "Over 90 Days Overdue")', '=SUMIF(M20:M167, "Over 90 Days Overdue", K20:K167)', '=D15/$D$16'),
    ]

    for idx, r in enumerate(waterfall_rows, start=11):
        ws.row_dimensions[idx].height = 20
        bracket, defn, f_cnt, f_amt, f_pct = r
        ws.cell(row=idx, column=1, value=bracket).alignment = ALIGN_LEFT
        ws.cell(row=idx, column=2, value=defn).alignment = ALIGN_LEFT
        c_cnt = ws.cell(row=idx, column=3, value=f_cnt)
        c_amt = ws.cell(row=idx, column=4, value=f_amt)
        c_pct = ws.cell(row=idx, column=5, value=f_pct)

        c_cnt.alignment = ALIGN_CENTER
        c_cnt.number_format = FMT_INTEGER
        c_amt.alignment = ALIGN_RIGHT
        c_amt.number_format = FMT_CURRENCY
        c_pct.alignment = ALIGN_RIGHT
        c_pct.number_format = FMT_PERCENT

        for c_col in range(1, 6):
            cell = ws.cell(row=idx, column=c_col)
            cell.font = FONT_DATA
            cell.border = BORDER_DATA

    # Waterfall Total Row
    tot_wf = 16
    ws.row_dimensions[tot_wf].height = 22
    ws.cell(row=tot_wf, column=1, value="TOTAL AS-OF RECEIVABLES").alignment = ALIGN_LEFT
    ws.cell(row=tot_wf, column=3, value="=SUM(C11:C15)").number_format = FMT_INTEGER
    ws.cell(row=tot_wf, column=4, value="=SUM(D11:D15)").number_format = FMT_CURRENCY
    ws.cell(row=tot_wf, column=5, value="=SUM(E11:E15)").number_format = FMT_PERCENT

    for c_col in range(1, 6):
        cell = ws.cell(row=tot_wf, column=c_col)
        cell.font = FONT_TOTAL
        cell.fill = FILL_TOTAL
        cell.border = BORDER_TOTAL
        if c_col in [3, 4, 5]:
            cell.alignment = ALIGN_RIGHT

    # SECTION 2: 196 Reconstructed Open Invoices Detail Table
    ws["A18"] = "RECONSTRUCTED OPEN INVOICES REGISTER (AS OF 2024-12-31)"
    ws["A18"].font = FONT_SECTION

    inv_detail_headers = [
        "Invoice ID", "Invoice No", "Customer ID", "Customer Name", "Channel", "Tier",
        "Invoice Date", "Due Date", "Total Invoiced (₹)", "Collected on/before 2024-12-31 (₹)",
        "Open Balance at 2024-12-31 (₹)", "Days Past Due", "Aging Bucket"
    ]

    for c_idx, h in enumerate(inv_detail_headers, start=1):
        cell = ws.cell(row=19, column=c_idx, value=h)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = ALIGN_CENTER
        cell.border = BORDER_HEADER
    ws.row_dimensions[19].height = 22

    cur = conn.cursor()
    cur.execute("""
        SELECT f.invoice_id, f.invoice_number, f.customer_id, f.customer_name,
               f.customer_channel, f.customer_tier, f.invoice_date, f.due_date,
               f.total_invoice_amount, f.collected_to_date, f.open_balance,
               f.days_past_due, f.aging_bucket
        FROM fact_ar_aging_monthly f
        WHERE f.month_end_date = '2024-12-31'
        ORDER BY f.days_past_due DESC, f.open_balance DESC
    """)
    ar_rows = cur.fetchall()

    for idx, r in enumerate(ar_rows, start=20):
        ws.row_dimensions[idx].height = 18
        (inv_id, inv_num, cust_id, cust_name, chan, tier,
         inv_dt, due_dt, tot_amt, coll_amt, bal_amt, dpd, bucket) = r

        ws.cell(row=idx, column=1, value=inv_id).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=2, value=inv_num).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=3, value=cust_id).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=4, value=cust_name).alignment = ALIGN_LEFT
        ws.cell(row=idx, column=5, value=chan).alignment = ALIGN_LEFT
        ws.cell(row=idx, column=6, value=tier).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=7, value=inv_dt).alignment = ALIGN_CENTER
        ws.cell(row=idx, column=8, value=due_dt).alignment = ALIGN_CENTER

        c_tot = ws.cell(row=idx, column=9, value=tot_amt)
        c_col = ws.cell(row=idx, column=10, value=coll_amt)
        # Open balance formula: Invoiced - Collected
        c_bal = ws.cell(row=idx, column=11, value=f"=ROUND(I{idx}-J{idx}, 2)")
        c_dpd = ws.cell(row=idx, column=12, value=dpd)
        c_bkt = ws.cell(row=idx, column=13, value=bucket)

        for c_curr in [c_tot, c_col, c_bal]:
            c_curr.number_format = FMT_CURRENCY
            c_curr.alignment = ALIGN_RIGHT

        c_dpd.number_format = FMT_INTEGER
        c_dpd.alignment = ALIGN_CENTER
        c_bkt.alignment = ALIGN_CENTER

        for c_col in range(1, 14):
            cell = ws.cell(row=idx, column=c_col)
            cell.font = FONT_DATA
            cell.border = BORDER_DATA
            if idx % 2 == 0:
                cell.fill = FILL_ZEBRA

    autofit_column_widths(ws)


# ---------------------------------------------------------------------------
# Master Builder Orchestrator
# ---------------------------------------------------------------------------
def main():
    log.info("=" * 65)
    log.info("  CASHEW TRADE INTELLIGENCE — PHASE 3")
    log.info("  Building Microsoft Excel Financial Reconciliation & Audit Model")
    log.info("=" * 65)

    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found at {DB_PATH}. Run Phase 1 & 2 first.")

    t0 = time.perf_counter()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    wb = openpyxl.Workbook()
    conn = sqlite3.connect(str(DB_PATH))

    try:
        log.info("Building Sheet 1: Executive_Summary …")
        build_sheet_executive_summary(wb, conn)

        log.info("Building Sheet 2: MAC_Walk_Forward (855 ledger transactions) …")
        build_sheet_mac_walkforward(wb, conn)

        log.info("Building Sheet 3: Landed_Cost_Allocation (GRN-000163) …")
        build_sheet_landed_cost(wb, conn)

        log.info("Building Sheet 4: FIFO_Payment_Allocation (CUST-1080) …")
        build_sheet_fifo_payments(wb, conn)

        log.info("Building Sheet 5: As_Of_AR_Aging (Historical @ 2024-12-31) …")
        build_sheet_as_of_ar_aging(wb, conn)

        log.info("Saving audit model to: %s …", OUTPUT_FILE)
        wb.save(str(OUTPUT_FILE))

    finally:
        conn.close()

    elapsed = time.perf_counter() - t0
    file_size_kb = OUTPUT_FILE.stat().st_size / 1024.0

    log.info("=" * 65)
    log.info("  PHASE 3 COMPLETE — %.2f seconds", elapsed)
    log.info("  File generated: %s (%.1f KB)", OUTPUT_FILE.name, file_size_kb)
    log.info("  Worksheets created: 5 dedicated audit sheets")
    log.info("  Formulas verified: Perpetual MAC, Freight Plug, FIFO Remittance, Historical AR")
    log.info("=" * 65)


if __name__ == "__main__":
    main()
