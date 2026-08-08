# Part 1B — SQL Fraud-Pattern Query Output

## Q1_distinct_high_risk_methods

```sql
SELECT DISTINCT payment_method
FROM transactions
WHERE risk_score >= 80
ORDER BY payment_method
LIMIT 10;
```

| payment_method   |
|:-----------------|
| Card             |
| Netbanking       |
| UPI              |
| Wallet           |


## Q2_merchants_high_chargeback_count

```sql
SELECT merchant_id, COUNT(*) AS chargeback_count
FROM transactions
WHERE status = 'chargeback'
GROUP BY merchant_id
HAVING COUNT(*) >= 1
ORDER BY chargeback_count DESC, merchant_id
LIMIT 15;
```

|   merchant_id |   chargeback_count |
|--------------:|-------------------:|
|            27 |                  3 |
|            29 |                  3 |
|            39 |                  3 |
|            10 |                  2 |
|            40 |                  2 |
|             3 |                  1 |
|             6 |                  1 |
|             7 |                  1 |
|             8 |                  1 |
|            11 |                  1 |
|            13 |                  1 |
|            19 |                  1 |
|            23 |                  1 |
|            24 |                  1 |
|            25 |                  1 |


## Q3_inner_join_merchant_category_spend

```sql
SELECT m.category, m.region, COUNT(*) AS txn_count, SUM(t.amount_inr) AS total_amount_inr
FROM transactions t
INNER JOIN merchants m ON t.merchant_id = m.merchant_id
GROUP BY m.category, m.region
ORDER BY total_amount_inr DESC
LIMIT 15;
```

| category      | region   |   txn_count |   total_amount_inr |
|:--------------|:---------|------------:|-------------------:|
| ecommerce     | North    |          63 |              42587 |
| travel        | South    |          49 |              38101 |
| food_delivery | East     |          51 |              34249 |
| grocery       | North    |          40 |              29460 |
| grocery       | West     |          35 |              23815 |
| entertainment | North    |          13 |              22687 |
| entertainment | South    |          34 |              21666 |
| ecommerce     | South    |          19 |              19981 |
| grocery       | East     |          39 |              18661 |
| travel        | East     |          12 |              18388 |
| ecommerce     | East     |          22 |              17328 |
| bill_payment  | East     |          26 |              15174 |
| entertainment | East     |          16 |              12534 |
| bill_payment  | West     |          20 |              11130 |
| travel        | North    |          22 |              10878 |


## Q4_left_join_users_txn_counts

```sql
SELECT u.user_id, u.signup_date, COUNT(t.transaction_id) AS txn_count
FROM users u
LEFT JOIN transactions t ON u.user_id = t.user_id
GROUP BY u.user_id, u.signup_date
ORDER BY txn_count ASC, u.user_id
LIMIT 15;
```

|   user_id | signup_date         |   txn_count |
|----------:|:--------------------|------------:|
|         2 | 2025-03-27 00:00:00 |           0 |
|         5 | 2024-11-09 00:00:00 |           0 |
|         7 | 2024-02-16 00:00:00 |           0 |
|         9 | 2025-04-22 00:00:00 |           0 |
|        10 | 2025-01-04 00:00:00 |           0 |
|        12 | 2025-04-12 00:00:00 |           0 |
|        18 | 2025-04-30 00:00:00 |           0 |
|        23 | 2024-07-09 00:00:00 |           0 |
|        27 | 2025-07-09 00:00:00 |           0 |
|        31 | 2024-05-07 00:00:00 |           0 |
|        34 | 2024-04-13 00:00:00 |           0 |
|        35 | 2024-09-20 00:00:00 |           0 |
|        37 | 2024-10-20 00:00:00 |           0 |
|        40 | 2025-07-14 00:00:00 |           0 |
|        43 | 2025-08-31 00:00:00 |           0 |


## Q5_chargeback_impact

```sql
SELECT
    COUNT(*) AS chargeback_txn_count,
    COUNT(DISTINCT user_id) AS unique_users_affected,
    SUM(amount_inr) AS total_chargeback_amount_inr
FROM transactions
WHERE status = 'chargeback';
```

|   chargeback_txn_count |   unique_users_affected |   total_chargeback_amount_inr |
|-----------------------:|------------------------:|------------------------------:|
|                     28 |                      27 |                         54472 |


## Q6_burner_accounts

```sql
SELECT t.transaction_id, t.user_id, u.signup_date, t.transaction_time,
       CAST(julianday(t.transaction_time) - julianday(u.signup_date) AS INTEGER) AS account_age_days,
       t.amount_inr
FROM transactions t
INNER JOIN users u ON t.user_id = u.user_id
WHERE t.status = 'chargeback'
  AND (julianday(t.transaction_time) - julianday(u.signup_date)) >= 0
  AND (julianday(t.transaction_time) - julianday(u.signup_date)) < 30
ORDER BY account_age_days ASC;
```

| transaction_id   |   user_id | signup_date         | transaction_time    |   account_age_days |   amount_inr |
|:-----------------|----------:|:--------------------|:--------------------|-------------------:|-------------:|
| TXN200006        |       357 | 2026-01-19 11:00:00 | 2026-01-23 11:00:00 |                  4 |         1999 |
| TXN200008        |       359 | 2026-01-18 22:00:00 | 2026-01-25 22:00:00 |                  7 |         2999 |
| TXN200010        |       361 | 2026-01-11 07:00:00 | 2026-01-20 07:00:00 |                  9 |         4999 |
| TXN200001        |       352 | 2025-12-31 12:00:00 | 2026-01-11 12:00:00 |                 11 |         4999 |
| TXN200002        |       353 | 2026-01-10 14:00:00 | 2026-01-21 14:00:00 |                 11 |         1999 |
| TXN200004        |       355 | 2026-01-05 12:00:00 | 2026-01-16 12:00:00 |                 11 |         4999 |
| TXN200005        |       356 | 2026-01-18 07:00:00 | 2026-01-29 07:00:00 |                 11 |         2999 |
| TXN200000        |       351 | 2026-01-15 06:00:00 | 2026-01-30 06:00:00 |                 15 |         1999 |
| TXN200011        |       362 | 2026-01-08 02:00:00 | 2026-01-23 02:00:00 |                 15 |         4999 |
| TXN200012        |       363 | 2026-01-06 17:00:00 | 2026-01-23 17:00:00 |                 17 |          999 |
| TXN200013        |       364 | 2026-01-04 22:00:00 | 2026-01-22 22:00:00 |                 18 |          999 |
| TXN200007        |       358 | 2026-01-06 05:00:00 | 2026-01-28 05:00:00 |                 22 |          999 |
| TXN200009        |       360 | 2025-12-22 13:00:00 | 2026-01-13 13:00:00 |                 22 |         1999 |
| TXN200014        |       365 | 2025-12-27 21:00:00 | 2026-01-18 21:00:00 |                 22 |         1999 |
| TXN200003        |       354 | 2025-12-29 19:00:00 | 2026-01-21 19:00:00 |                 23 |         4999 |


## Q7_velocity_attacks

```sql
SELECT user_id,
       datetime((strftime('%s', transaction_time) / 600) * 600, 'unixepoch') AS bucket_start,
       COUNT(*) AS txns_in_bucket
FROM transactions
GROUP BY user_id, bucket_start
HAVING COUNT(*) >= 3
ORDER BY user_id, bucket_start;
```

|   user_id | bucket_start        |   txns_in_bucket |
|----------:|:--------------------|-----------------:|
|        59 | 2026-01-09 21:00:00 |                4 |
|        73 | 2026-01-12 09:00:00 |                4 |
|       154 | 2026-01-02 22:00:00 |                4 |
|       200 | 2026-01-01 22:00:00 |                4 |
|       229 | 2026-01-12 12:00:00 |                4 |
|       287 | 2026-01-14 14:00:00 |                4 |
|       314 | 2026-01-02 18:00:00 |                4 |
|       345 | 2026-01-23 09:00:00 |                4 |

