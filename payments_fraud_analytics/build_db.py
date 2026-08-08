"""
Builds paytm_payments.db: a normalized SQLite schema (merchants, users, transactions)
loaded from merchants.csv, users.csv, ledger.csv.
Run this from inside payments_fraud_analytics/ after generate_data.py.
"""
import sqlite3
import pandas as pd
import os

DB_PATH = "paytm_payments.db"
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.executescript("""
CREATE TABLE merchants (
    merchant_id INTEGER PRIMARY KEY,
    merchant_name TEXT NOT NULL,
    category TEXT NOT NULL,
    region TEXT NOT NULL
);

CREATE TABLE users (
    user_id INTEGER PRIMARY KEY,
    signup_date TEXT NOT NULL
);

CREATE TABLE transactions (
    transaction_id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    merchant_id INTEGER NOT NULL,
    transaction_time TEXT NOT NULL,
    amount_inr INTEGER NOT NULL,
    payment_method TEXT NOT NULL,
    status TEXT NOT NULL,
    risk_score INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (merchant_id) REFERENCES merchants(merchant_id)
);
""")

merchants = pd.read_csv("merchants.csv")
users = pd.read_csv("users.csv")
ledger = pd.read_csv("ledger.csv")

merchants.to_sql("merchants", conn, if_exists="append", index=False)
users.to_sql("users", conn, if_exists="append", index=False)
ledger.to_sql("transactions", conn, if_exists="append", index=False)

conn.commit()
print("Row counts -> merchants:", cur.execute("SELECT COUNT(*) FROM merchants").fetchone()[0])
print("Row counts -> users:", cur.execute("SELECT COUNT(*) FROM users").fetchone()[0])
print("Row counts -> transactions:", cur.execute("SELECT COUNT(*) FROM transactions").fetchone()[0])
conn.close()
