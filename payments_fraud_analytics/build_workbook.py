"""
Part 1A — builds merchant_workbook.xlsx using openpyxl.
Formulas are written as live Excel formulas (not hardcoded values); run
recalc.py afterwards so they carry cached results.
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ledger = pd.read_csv("ledger.csv", parse_dates=["transaction_time"])
merchants = pd.read_csv("merchants.csv")

N = len(ledger)  # 547
LAST_ROW = N + 1  # header is row 1

wb = Workbook()

HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF")
HEADER_FILL = PatternFill("solid", fgColor="0B5FFF")
BASE_FONT = Font(name="Arial", size=10)
FLAG_FILL = PatternFill("solid", fgColor="FFCCCC")

def style_header(ws, row, ncols):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center")

# ---------------- Sheet: merchants ----------------
ws_m = wb.active
ws_m.title = "merchants"
ws_m.append(["merchant_id", "merchant_name", "category", "region"])
for _, r in merchants.iterrows():
    ws_m.append([int(r.merchant_id), r.merchant_name, r.category, r.region])
style_header(ws_m, 1, 4)
for col in range(1, 5):
    ws_m.column_dimensions[get_column_letter(col)].width = 16

# ---------------- Sheet: fee_tiers (HLOOKUP source) ----------------
ws_f = wb.create_sheet("fee_tiers")
ws_f.append(["metric", "UPI", "Wallet", "Card", "Netbanking"])
ws_f.append(["mdr_fee_pct", 0.003, 0.005, 0.009, 0.0065])
ws_f["A3"] = "Assumption: illustrative MDR-style fee tiers chosen for this exercise " \
             "(UPI 0.30%, Wallet 0.50%, Card 0.90%, Netbanking 0.65%); not actual Paytm rates."
style_header(ws_f, 1, 5)
ws_f.column_dimensions["A"].width = 40
for col in "BCDE":
    ws_f.column_dimensions[col].width = 12
ws_f["B2"].number_format = "0.00%"
ws_f["C2"].number_format = "0.00%"
ws_f["D2"].number_format = "0.00%"
ws_f["E2"].number_format = "0.00%"

# ---------------- Sheet: transactions_view ----------------
ws_t = wb.create_sheet("transactions_view")
headers = ["transaction_id", "user_id", "merchant_id", "transaction_time", "amount_inr",
           "payment_method", "status", "risk_score",
           "merchant_name", "category", "region", "mdr_fee_pct",
           "txn_date", "merchant_daily_total", "high_value_merchant_day",
           "merchant_date_key", "is_first_occurrence_of_merchant_day"]
ws_t.append(headers)
style_header(ws_t, 1, len(headers))

for i, r in enumerate(ledger.itertuples(index=False), start=2):
    ws_t.cell(row=i, column=1, value=r.transaction_id)
    ws_t.cell(row=i, column=2, value=int(r.user_id))
    ws_t.cell(row=i, column=3, value=int(r.merchant_id))
    dt_cell = ws_t.cell(row=i, column=4, value=r.transaction_time.to_pydatetime())
    dt_cell.number_format = "yyyy-mm-dd hh:mm"
    ws_t.cell(row=i, column=5, value=int(r.amount_inr))
    ws_t.cell(row=i, column=6, value=r.payment_method)
    ws_t.cell(row=i, column=7, value=r.status)
    ws_t.cell(row=i, column=8, value=int(r.risk_score))

    # I: merchant_name -- VLOOKUP, fixed range with $ absolute refs, IFERROR wrapped
    ws_t.cell(row=i, column=9,
              value=f'=IFERROR(VLOOKUP(C{i},merchants!$A$2:$D$41,2,FALSE),"Merchant not found")')
    # J: category
    ws_t.cell(row=i, column=10,
              value=f'=IFERROR(VLOOKUP(C{i},merchants!$A$2:$D$41,3,FALSE),"Merchant not found")')
    # K: region
    ws_t.cell(row=i, column=11,
              value=f'=IFERROR(VLOOKUP(C{i},merchants!$A$2:$D$41,4,FALSE),"Merchant not found")')
    # L: mdr_fee_pct -- HLOOKUP demonstration
    ws_t.cell(row=i, column=12,
              value=f'=IFERROR(HLOOKUP(F{i},fee_tiers!$B$1:$E$2,2,FALSE),"Method not found")')
    ws_t.cell(row=i, column=12).number_format = "0.00%"
    # M: txn_date -- helper, date-only part of the datetime
    ws_t.cell(row=i, column=13, value=f'=INT(D{i})')
    ws_t.cell(row=i, column=13).number_format = "yyyy-mm-dd"
    # N: merchant_daily_total -- this merchant's total amount_inr on this same date
    #    (equivalent to the per-merchant/per-day pivot total the rule references)
    ws_t.cell(row=i, column=14,
              value=f'=SUMIFS($E$2:$E${LAST_ROW},$C$2:$C${LAST_ROW},C{i},$M$2:$M${LAST_ROW},M{i})')
    # O: high_value_merchant_day -- nested IF/AND classification
    #    Rule (stated exactly, per brief): flag "High-Value Merchant Day" when this
    #    merchant's total transaction amount on this date exceeds INR 5,000 AND the
    #    merchant's region is NOT "East".
    ws_t.cell(row=i, column=15,
              value=f'=IF(AND(N{i}>5000,K{i}<>"East"),"High-Value Merchant Day","No")')
    # P: merchant_date_key -- helper for unique-day counting
    ws_t.cell(row=i, column=16, value=f'=C{i}&"_"&TEXT(M{i},"yyyy-mm-dd")')
    # Q: is_first_occurrence_of_merchant_day -- helper: 1 the first time this
    #    merchant/date pair appears scanning top-down, else 0 (used to count unique
    #    transacting days per merchant without an array formula)
    ws_t.cell(row=i, column=17, value=f'=IF(COUNTIF($P$2:P{i},P{i})=1,1,0)')

for col, width in zip("ABCDEFGHIJKLMNOPQ",
                       [14, 9, 11, 17, 11, 14, 11, 10, 15, 14, 10, 11, 12, 16, 20, 20, 12]):
    ws_t.column_dimensions[col].width = width

# ---------------- Sheet: pivot_summary ----------------
ws_p = wb.create_sheet("pivot_summary")
ws_p["A1"] = "Pivot-style summary: total amount_inr and transaction count by merchant_id x status"
ws_p["A1"].font = Font(name="Arial", bold=True, size=11)
ws_p["A2"] = ("Built with SUMIFS/COUNTIFS against the transactions_view sheet in place of a "
              "native Excel PivotTable object, so every cell stays a live formula that "
              "recalculates if the underlying ledger changes (see README for rationale).")
ws_p["A2"].font = Font(name="Arial", italic=True, size=9)

statuses = ["captured", "failed", "chargeback"]
row0 = 4
headers2 = ["merchant_id", "merchant_name"]
for s in statuses:
    headers2 += [f"{s}_amount_inr", f"{s}_count"]
ws_p.append([""] * (row0 - 1))  # padding not needed, we'll just place directly
for c, h in enumerate(headers2, start=1):
    ws_p.cell(row=row0, column=c, value=h)
style_header(ws_p, row0, len(headers2))

merchant_ids = sorted(merchants["merchant_id"].unique().tolist())
for ridx, mid in enumerate(merchant_ids, start=row0 + 1):
    ws_p.cell(row=ridx, column=1, value=mid)
    ws_p.cell(row=ridx, column=2,
              value=f'=VLOOKUP(A{ridx},merchants!$A$2:$D$41,2,FALSE)')
    col = 3
    for s in statuses:
        ws_p.cell(row=ridx, column=col,
                   value=(f'=SUMIFS(transactions_view!$E$2:$E${LAST_ROW},'
                          f'transactions_view!$C$2:$C${LAST_ROW},A{ridx},'
                          f'transactions_view!$G$2:$G${LAST_ROW},"{s}")'))
        ws_p.cell(row=ridx, column=col + 1,
                   value=(f'=COUNTIFS(transactions_view!$C$2:$C${LAST_ROW},A{ridx},'
                          f'transactions_view!$G$2:$G${LAST_ROW},"{s}")'))
        col += 2

last_pivot_row = row0 + len(merchant_ids)

# Count-vs-count-unique comparison for at least 5 merchants (doing all 40 here)
cmp_header_row = last_pivot_row + 3
ws_p.cell(row=cmp_header_row, column=1,
          value="Count vs. count-unique comparison (total transactions vs. unique days transacted)")
ws_p.cell(row=cmp_header_row, column=1).font = Font(name="Arial", bold=True, size=11)
cmp_col_row = cmp_header_row + 1
for c, h in enumerate(["merchant_id", "merchant_name", "total_transaction_count",
                        "unique_days_transacted"], start=1):
    ws_p.cell(row=cmp_col_row, column=c, value=h)
style_header(ws_p, cmp_col_row, 4)

for ridx, mid in enumerate(merchant_ids, start=cmp_col_row + 1):
    ws_p.cell(row=ridx, column=1, value=mid)
    ws_p.cell(row=ridx, column=2, value=f'=VLOOKUP(A{ridx},merchants!$A$2:$D$41,2,FALSE)')
    ws_p.cell(row=ridx, column=3,
              value=(f'=COUNTIF(transactions_view!$C$2:$C${LAST_ROW},A{ridx})'))
    ws_p.cell(row=ridx, column=4,
              value=(f'=SUMIF(transactions_view!$C$2:$C${LAST_ROW},A{ridx},'
                     f'transactions_view!$Q$2:$Q${LAST_ROW})'))

for col, width in zip("ABCDEFGH", [12, 16, 15, 12, 15, 12, 15, 12]):
    ws_p.column_dimensions[col].width = width

wb.save("merchant_workbook.xlsx")
print("merchant_workbook.xlsx written:", N, "transaction rows,", len(merchant_ids), "merchants")
