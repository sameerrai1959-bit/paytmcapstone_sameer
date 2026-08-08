# Paytm FinTech Analytics & AI Platform

Capstone project for the Executive Certification in FinTech & Artificial Intelligence.

This repository brings the three parts of the assignment together in one project. All datasets are
synthetic and were generated using the fixed seeds given in the assignment.

| Part | Folder | Marks | Area |
|---|---|---:|---|
| 1 | `payments_fraud_analytics` | 35 | Payments and fraud analytics |
| 2 | `credit_risk_lending_ml` | 40 | Credit risk and lending ML |
| 3 | `ai_advisory_blockchain` | 25 | Advisory, valuation and blockchain risk |

## Setup

Each part has its own `requirements.txt`.

```bash
python3 -m venv venv
source venv/bin/activate

pip install -r payments_fraud_analytics/requirements.txt
pip install -r credit_risk_lending_ml/requirements.txt
pip install -r ai_advisory_blockchain/requirements.txt
```

## Running the project

### Part 1 — Payments & Fraud Analytics

Run these commands from the Part 1 folder:

```bash
cd payments_fraud_analytics
python generate_data.py
python build_workbook.py
python build_db.py
python fraud_queries.py
python reconcile.py
python dashboard.py
```

`generate_data.py` creates the four required CSV files. `build_db.py` recreates the SQLite database,
so the database file itself does not need to be stored in the repository.

### Part 2 — Credit Risk & Lending ML

```bash
cd credit_risk_lending_ml
python generate_data.py
python preprocess.py
python models.py
python anomaly_detection.py
```

The scripts recreate the processed data and analysis outputs when they are run.

### Part 3 — Advisory & Blockchain Risk

The required runs use the deterministic local mode, so no API key is needed.

```bash
cd ai_advisory_blockchain
MOCK_LLM=1 python advisory_agent.py
MOCK_LLM=1 python extract_disclosure.py
MOCK_LLM=1 python debate.py
python dcf_calculator.py
```

The blockchain risk note is a written deliverable and does not need a script.

## Main design choices

### Part 1

The merchant workbook uses fixed-range `VLOOKUP` formulas with error handling, an `HLOOKUP` fee-tier
example, a nested `IF/AND` rule for high-value merchant days, and a merchant/status summary with
unique-day counts.

The SQL section uses a normalized SQLite structure with merchants, users and transactions. The
queries cover the required filtering, grouping, joins, burner-account checks and velocity checks.

The reconciliation script compares transaction IDs first and then checks amount and status for
transactions found in both files. The dashboard is saved as four PNG layers: headline metrics,
trends, breakdowns and the top-merchant detail table.

### Part 2

I kept all thin-file applicants in the dataset and created `is_thin_file` before the train/test
split. The bureau-score median is calculated from the training set only, then used for both splits.
Employment type is one-hot encoded and numeric variables are scaled using a `StandardScaler` fitted
only on training data.

Both Logistic Regression and Decision Tree are trained on the same split. Logistic Regression gave
the stronger held-out results, including an AUC of 0.719 compared with 0.531 for the tree. The
risk-pricing tiers also show increasing observed default rates from the lowest to highest risk
group. Isolation Forest caught 11 of the 15 seeded anomalies, giving 73.3% recall.

### Part 3

The advisory agent follows the required Think → Act → Observe flow. The portfolio allocations are
fixed by the investor risk category, and CAPM returns are calculated from beta rather than the
separate analyst-return field. Portfolio volatility uses the required 0.3 pairwise correlation.

The advisory run escalates the two Aggressive profiles because their portfolio volatility is above
20%. Disclosure extraction and the debate example use the deterministic `MOCK_LLM=1` path. The DCF
uses unlevered FCFF, CAPM-based cost of equity, an illustrative cost of debt and a 3×3 sensitivity
table. The blockchain appendix covers stablecoins, DAO/tokenomics risk, crypto allocation and the
T.A.N.G. fraud framework.

## Repository structure

```text
.
├── README.md
├── .gitignore
├── payments_fraud_analytics/
│   ├── generate_data.py
│   ├── merchants.csv
│   ├── users.csv
│   ├── ledger.csv
│   ├── gateway_export.csv
│   ├── build_workbook.py
│   ├── merchant_workbook.xlsx
│   ├── build_db.py
│   ├── fraud_queries.py
│   ├── sql_query_output.md
│   ├── reconcile.py
│   ├── reconciliation_report.md
│   ├── dashboard.py
│   ├── dashboard_charts/
│   ├── requirements.txt
│   └── README.md
├── credit_risk_lending_ml/
│   ├── generate_data.py
│   ├── credit_applicants.csv
│   ├── txn_behaviour.csv
│   ├── preprocess.py
│   ├── models.py
│   ├── model_metrics_report.md
│   ├── roc_curve.png
│   ├── anomaly_detection.py
│   ├── anomaly_detection_report.md
│   ├── requirements.txt
│   └── README.md
└── ai_advisory_blockchain/
    ├── stock_universe.py
    ├── investor_profiles.py
    ├── disclosure_snippets.py
    ├── advisory_agent.py
    ├── advisory_agent_run_log.md
    ├── extract_disclosure.py
    ├── disclosure_extraction_run_log.md
    ├── debate.py
    ├── debate_run_log.md
    ├── dcf_calculator.py
    ├── dcf_report.md
    ├── blockchain_risk_note.md
    ├── requirements.txt
    └── README.md
```
