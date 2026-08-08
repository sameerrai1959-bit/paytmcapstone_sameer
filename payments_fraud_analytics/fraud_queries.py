"""
Runs the required fraud-pattern SQL queries against paytm_payments.db and prints
their output. Output is also captured to sql_query_output.md for the repo record.
Run from inside payments_fraud_analytics/ after build_db.py.
"""
import sqlite3
import pandas as pd

conn = sqlite3.connect("paytm_payments.db")

QUERIES = {}

# 1. SELECT / WHERE / ORDER BY / LIMIT / DISTINCT
QUERIES["Q1_distinct_high_risk_methods"] = """
SELECT DISTINCT payment_method
FROM transactions
WHERE risk_score >= 80
ORDER BY payment_method
LIMIT 10;
"""

# 2. GROUP BY / HAVING
QUERIES["Q2_merchants_high_chargeback_count"] = """
SELECT merchant_id, COUNT(*) AS chargeback_count
FROM transactions
WHERE status = 'chargeback'
GROUP BY merchant_id
HAVING COUNT(*) >= 1
ORDER BY chargeback_count DESC, merchant_id
LIMIT 15;
"""

# 3. INNER JOIN
QUERIES["Q3_inner_join_merchant_category_spend"] = """
SELECT m.category, m.region, COUNT(*) AS txn_count, SUM(t.amount_inr) AS total_amount_inr
FROM transactions t
INNER JOIN merchants m ON t.merchant_id = m.merchant_id
GROUP BY m.category, m.region
ORDER BY total_amount_inr DESC
LIMIT 15;
"""

# 4. LEFT JOIN (every user, even those with zero transactions, still appears)
QUERIES["Q4_left_join_users_txn_counts"] = """
SELECT u.user_id, u.signup_date, COUNT(t.transaction_id) AS txn_count
FROM users u
LEFT JOIN transactions t ON u.user_id = t.user_id
GROUP BY u.user_id, u.signup_date
ORDER BY txn_count ASC, u.user_id
LIMIT 15;
"""

# 5. Chargeback impact quantification
QUERIES["Q5_chargeback_impact"] = """
SELECT
    COUNT(*) AS chargeback_txn_count,
    COUNT(DISTINCT user_id) AS unique_users_affected,
    SUM(amount_inr) AS total_chargeback_amount_inr
FROM transactions
WHERE status = 'chargeback';
"""

# 6. Burner-account detection: signup <30 days before txn, chargeback status,
#    boundary 0 <= (txn_time - signup_date).days < 30
QUERIES["Q6_burner_accounts"] = """
SELECT t.transaction_id, t.user_id, u.signup_date, t.transaction_time,
       CAST(julianday(t.transaction_time) - julianday(u.signup_date) AS INTEGER) AS account_age_days,
       t.amount_inr
FROM transactions t
INNER JOIN users u ON t.user_id = u.user_id
WHERE t.status = 'chargeback'
  AND (julianday(t.transaction_time) - julianday(u.signup_date)) >= 0
  AND (julianday(t.transaction_time) - julianday(u.signup_date)) < 30
ORDER BY account_age_days ASC;
"""

# 7. Velocity-attack detection: 3+ transactions within any 10-minute bucket, same user
QUERIES["Q7_velocity_attacks"] = """
SELECT user_id,
       datetime((strftime('%s', transaction_time) / 600) * 600, 'unixepoch') AS bucket_start,
       COUNT(*) AS txns_in_bucket
FROM transactions
GROUP BY user_id, bucket_start
HAVING COUNT(*) >= 3
ORDER BY user_id, bucket_start;
"""

output_lines = []
for name, sql in QUERIES.items():
    df = pd.read_sql_query(sql, conn)
    output_lines.append(f"## {name}\n")
    output_lines.append("```sql" + sql + "```\n")
    output_lines.append(df.to_markdown(index=False))
    output_lines.append("\n")
    print(f"\n=== {name} ===  ({len(df)} rows)")
    print(df.head(20).to_string(index=False))

with open("sql_query_output.md", "w") as f:
    f.write("# Part 1B — SQL Fraud-Pattern Query Output\n\n")
    f.write("\n".join(output_lines))

# sanity checks against seeded counts
burner = pd.read_sql_query(QUERIES["Q6_burner_accounts"], conn)
velocity = pd.read_sql_query(QUERIES["Q7_velocity_attacks"], conn)
print(f"\nBurner-account rows surfaced: {len(burner)} (need >= 15)")
print(f"Velocity-attack clusters surfaced: {len(velocity)} (need >= 8)")

conn.close()
