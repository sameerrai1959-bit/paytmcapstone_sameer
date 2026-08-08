# Part 1C — Reconciliation Report

Ledger rows: 547

- Missing in gateway export: 27 (4.9%, expected ~5%)
- Missing in ledger (extra in gateway): 10 (1.8%, expected ~2%)
- Amount mismatches: 16 (2.9%, expected ~3%)
- Status mismatches: 9 (1.6%, expected ~2%)

## Sample: amount mismatches

| transaction_id   |   amount_inr_ledger |   amount_inr_gateway |   amount_diff_inr |
|:-----------------|--------------------:|---------------------:|------------------:|
| TXN100011        |                2999 |                 2949 |               -50 |
| TXN100019        |                  49 |                   99 |                50 |
| TXN100039        |                1499 |                 1399 |              -100 |
| TXN100204        |                  49 |                  -51 |              -100 |
| TXN100218        |                  49 |                   -1 |               -50 |
| TXN100252        |                 299 |                  349 |                50 |
| TXN100270        |                 799 |                  899 |               100 |
| TXN100278        |                 149 |                   99 |               -50 |
| TXN100284        |                1499 |                 1399 |              -100 |
| TXN100286        |                  49 |                  149 |               100 |

## Sample: status mismatches

| transaction_id   | status_ledger   | status_gateway   |
|:-----------------|:----------------|:-----------------|
| TXN100042        | captured        | failed           |
| TXN100215        | captured        | failed           |
| TXN100267        | captured        | failed           |
| TXN100300        | captured        | failed           |
| TXN100392        | captured        | failed           |
| TXN100414        | captured        | failed           |
| TXN100487        | captured        | failed           |
| TXN200008        | chargeback      | failed           |
| TXN300027        | captured        | failed           |