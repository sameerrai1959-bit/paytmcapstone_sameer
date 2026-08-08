# Part 2B — Model Comparison & Risk Pricing

## Metrics comparison

|                     |   accuracy |   precision |   recall |       f1 |     auc |
|:--------------------|-----------:|------------:|---------:|---------:|--------:|
| Logistic Regression |       0.76 |    0.388889 |     0.35 | 0.368421 | 0.71875 |
| Decision Tree       |       0.67 |    0.24     |     0.3  | 0.266667 | 0.53125 |

## Confusion matrices

**Logistic Regression**: [[69, 11], [13, 7]] (rows=actual[0,1], cols=predicted[0,1])

**Decision Tree**: [[61, 19], [14, 6]] (rows=actual[0,1], cols=predicted[0,1])


## Risk-based pricing table

| risk_tier             |   n_applicants |   avg_predicted_proba |   actual_default_rate | illustrative_interest_rate_pct   |
|:----------------------|---------------:|----------------------:|----------------------:|:---------------------------------|
| Tier 1 (Lowest Risk)  |             25 |             0.0201721 |                  0.08 | 10-12%                           |
| Tier 2                |             25 |             0.0730435 |                  0.12 | 13-16%                           |
| Tier 3                |             25 |             0.234028  |                  0.2  | 17-22%                           |
| Tier 4 (Highest Risk) |             25 |             0.587613  |                  0.4  | 23-30%                           |

Monotonically increasing observed default rate across tiers: True
