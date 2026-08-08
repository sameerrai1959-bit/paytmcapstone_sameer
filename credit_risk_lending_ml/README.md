# Part 2 — Credit Risk & Lending ML

## How to run

```bash
cd credit_risk_lending_ml
pip install -r requirements.txt
python generate_data.py
python preprocess.py
python models.py
python anomaly_detection.py
```

The processed CSVs are generated when `preprocess.py` runs, and the scored anomaly file is generated
by `anomaly_detection.py`; these intermediate files are not kept in the final submission.

## Part A — EDA and preprocessing

The generated dataset has a **20.25% default rate** (81 out of 400 applicants). Exactly **20.00%**
(80 applicants) are missing a `credit_bureau_score`, representing the thin-file group.

I kept those applicants rather than dropping them. The processing order was:

1. Create `is_thin_file` directly from whether the bureau score is missing.
2. Split the data 75/25 using stratification on `default` and `random_state=42`. Since the positive
   class is about 20%, stratification keeps the class mix reasonably consistent between train and
   test.
3. Calculate the non-missing bureau-score median from the training set only. In this run it was
   **612.0**. Use that value to fill missing scores in both train and test.
4. One-hot encode `employment_type`, since the three categories do not have a natural order.
5. Fit `StandardScaler` on the training numeric features and use that fitted scaler for the test set.

This order avoids using information from the test set when fitting the preprocessing steps.

## Part B — Classification

| Metric | Logistic Regression | Decision Tree |
|---|---:|---:|
| Accuracy | 0.760 | 0.670 |
| Precision | 0.389 | 0.240 |
| Recall | 0.350 | 0.300 |
| F1 | 0.368 | 0.267 |
| AUC | 0.719 | 0.531 |

The full confusion matrices and ROC curve are in `model_metrics_report.md` and `roc_curve.png`.

### Risk-based pricing

| Tier | Applicants | Avg. predicted P(default) | Actual default rate | Illustrative rate |
|---|---:|---:|---:|---|
| Tier 1 — Lowest risk | 25 | 2.0% | 8% | 10–12% |
| Tier 2 | 25 | 7.3% | 12% | 13–16% |
| Tier 3 | 25 | 23.4% | 20% | 17–22% |
| Tier 4 — Highest risk | 25 | 58.8% | 40% | 23–30% |

The observed default rate increases from 8% to 40% across the four tiers. That makes the predicted
probability useful for risk-based pricing even though the 0.5 classification threshold is not
perfect.

## Part C — Anomaly detection

Isolation Forest was run with a contamination of **15/265 = 0.0566**, matching the injected anomaly
proportion. It flagged 15 rows as anomalous, including **11 of the 15 seeded `BTXNA*` rows**. That
gives a recall of **73.33%** against the seeded ground truth.

The four missed seeded anomalies show that the method does not catch every unusual transaction just
because it was injected as an anomaly. The result is therefore a useful check of how the model
behaves rather than a tuned score.

## Part D — Bias awareness

The dataset does not contain gender or location fields, but some of the available variables could
still act as proxies in a real lending system. `employment_type` is one example because employment
patterns can be related to age, income and access to formal credit. `monthly_income_inr` and
`credit_bureau_score` can also reflect differences in access to financial products and economic
opportunity.

Before deployment, I would use a **maker-checker review for declined thin-file applicants**. An
applicant with `is_thin_file=1` would get a human review before a final decline. This focuses manual
review on the group most affected by the missing bureau information while keeping the overall
process scalable.

## Final recommendation

| Metric | Logistic Regression | Decision Tree | Isolation Forest |
|---|---:|---:|---:|
| Accuracy | 0.760 | 0.670 | — |
| Precision | 0.389 | 0.240 | — |
| Recall | 0.350 | 0.300 | — |
| F1 | 0.368 | 0.267 | — |
| AUC | 0.719 | 0.531 | — |
| Anomaly recall | — | — | 73.3% |

I would choose **Logistic Regression** from the two classifiers tested. Its AUC of 0.719 is clearly
better than the tree's 0.531, and it also has higher precision, recall and F1. The risk tiers move
in the expected direction, which is useful when the model output is used for pricing. For a real
deployment I would still test additional models and keep the anomaly signal separate from the
credit decision.

## Files

The folder contains the source data, generation and modelling scripts, the model evaluation report,
ROC chart, anomaly report, requirements file and this README.
