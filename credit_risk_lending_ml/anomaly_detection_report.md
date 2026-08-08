# Part 2C — Isolation Forest Anomaly Detection

- Contamination rate used: 0.0566 (15/265, matching the injected anomaly proportion)
- Total rows flagged as anomalous: 15
- Seeded anomalies (BTXNA*): 15
- Seeded anomalies correctly flagged: 11
- **Recall against seeded ground truth: 73.33%**

## Seeded anomaly detection detail

| txn_id   |   txn_hour |   is_new_device |   txn_amount_inr |   anomaly_flag |
|:---------|-----------:|----------------:|-----------------:|---------------:|
| BTXNA0   |          2 |               1 |            24999 |             -1 |
| BTXNA1   |          3 |               1 |            19999 |              1 |
| BTXNA2   |          1 |               1 |            19999 |              1 |
| BTXNA3   |          4 |               1 |            19999 |             -1 |
| BTXNA4   |          4 |               1 |            14999 |             -1 |
| BTXNA5   |          4 |               1 |            19999 |             -1 |
| BTXNA6   |          4 |               1 |            14999 |             -1 |
| BTXNA7   |          2 |               1 |            19999 |             -1 |
| BTXNA8   |          2 |               1 |            14999 |             -1 |
| BTXNA9   |          3 |               1 |            19999 |              1 |
| BTXNA10  |          2 |               1 |            24999 |             -1 |
| BTXNA11  |          1 |               1 |            24999 |             -1 |
| BTXNA12  |          1 |               1 |            14999 |             -1 |
| BTXNA13  |          4 |               1 |            14999 |             -1 |
| BTXNA14  |          1 |               1 |            19999 |              1 |