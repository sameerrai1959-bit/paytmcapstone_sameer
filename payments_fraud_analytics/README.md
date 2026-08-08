# Part 1 — Payments & Fraud Analytics

## How to run

Run the commands from this folder:

```bash
cd payments_fraud_analytics
pip install -r requirements.txt
python generate_data.py
python build_workbook.py
python build_db.py
python fraud_queries.py
python reconcile.py
python dashboard.py
```

`build_db.py` recreates the SQLite database, so the database file is not included in the final
submission.

## Part A — Excel workbook

`merchant_workbook.xlsx` contains four sheets:

- `merchants` — source data for the merchant lookups
- `fee_tiers` — the horizontal table used for the HLOOKUP example
- `transactions_view` — the 547 transaction rows with the added lookup and classification fields
- `pivot_summary` — merchant/status totals and the unique-day comparison

The merchant fields use a fixed absolute lookup range and `IFERROR` to return `"Merchant not found"`
when a merchant ID cannot be found.

For the HLOOKUP example I used these illustrative fee percentages: UPI 0.30%, Wallet 0.50%, Card
0.90% and Netbanking 0.65%. These are assumptions for the exercise, not actual Paytm rates.

A transaction is labelled `"High-Value Merchant Day"` when that merchant's total transaction
amount for the calendar date is above INR 5,000 and the merchant is not in the East region. The
workbook also includes the requested merchant/status summary and unique transacting-day comparison.

## Part B — SQL fraud checks

The SQLite schema has `merchants`, `users` and `transactions` tables with primary and foreign keys.
The SQL script runs seven queries covering the required filtering, grouping, joins and fraud checks.

Key results from the committed run:

- Chargebacks: 28 transactions, 27 users affected, INR 54,472 total.
- Burner accounts: all 15 seeded burner-account transactions are returned using the boundary
  `0 <= age_days < 30`.
- Velocity attacks: all 8 seeded clusters are returned using 10-minute time buckets.

The complete SQL and output are in `sql_query_output.md`.

## Part C — Payment reconciliation

`reconcile_payments(ledger_df, gateway_df)` first compares transaction IDs using set operations.
For IDs present in both files it uses `pd.merge` to check amount and status.

On the committed data the discrepancies are:

| Check | Count | Approx. rate |
|---|---:|---:|
| Missing in gateway | 27 | 4.9% |
| Extra in gateway | 10 | 1.8% |
| Amount mismatch | 16 | 2.9% |
| Status mismatch | 9 | 1.6% |

The numbers are close to the intended 5% / 3% / 2% / 2% injections because the random selections
can overlap.

## Part D — Dashboard

The dashboard is saved in `dashboard_charts/` as four images.

- **Headline:** total GMV is about INR 382,603, success rate is 85.6%, reconciliation match rate is
  90.5%, and the count-based chargeback ratio is 5.12%.
- **Trends:** daily GMV is fairly uneven because the data is random, while chargebacks are more
  noticeable later in the month because the burner-account rows were injected into days 10–29.
- **Breakdown:** UPI has the largest GMV, which is consistent with its 55% sampling weight.
  Category totals are more spread out because merchant categories were assigned independently.
- **Details:** the top-10 merchant table flags merchants with a chargeback ratio above 1%. With
  relatively small transaction counts, one or two chargebacks can be enough to trigger the flag, so
  this would need a minimum-volume rule in a real system.

## Files

The folder contains the seed scripts and source CSVs, the Excel workbook, SQL scripts and output, the reconciliation script and report,
the dashboard code and images, and the requirements file.
