"""
Part 1D — Four-layer analytics dashboard.
Generates saved chart images (headline scorecards, trends, breakdowns, details table)
plus prints the written interpretation text used in the README.
"""
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")

from reconcile import reconcile_payments

ledger = pd.read_csv("ledger.csv", parse_dates=["transaction_time"])
gateway = pd.read_csv("gateway_export.csv", parse_dates=["transaction_time"])
merchants = pd.read_csv("merchants.csv")

import os
os.makedirs("dashboard_charts", exist_ok=True)

# ---------- Headline scorecards ----------
total_gmv = ledger["amount_inr"].sum()
success_rate = (ledger["status"] == "captured").mean()

# match_rate: identical amount_inr AND identical status in both files, transaction_id present in both
merged = pd.merge(ledger, gateway, on="transaction_id", suffixes=("_l", "_g"))
matched = merged[
    (merged["amount_inr_l"] == merged["amount_inr_g"]) &
    (merged["status_l"] == merged["status_g"])
]
match_rate = len(matched) / len(ledger)

chargeback_ratio_headline = (ledger["status"] == "chargeback").mean()

fig, ax = plt.subplots(figsize=(10, 2.2))
ax.axis("off")
scorecards = [
    ("Total GMV", f"Rs {total_gmv:,.0f}"),
    ("Success Rate", f"{success_rate:.1%}"),
    ("Reconciliation Match Rate", f"{match_rate:.1%}"),
    ("Chargeback Ratio", f"{chargeback_ratio_headline:.2%}"),
]
for i, (label, value) in enumerate(scorecards):
    ax.text(0.02 + i * 0.25, 0.65, value, fontsize=18, fontweight="bold", transform=ax.transAxes)
    ax.text(0.02 + i * 0.25, 0.25, label, fontsize=10, color="dimgray", transform=ax.transAxes)
plt.suptitle("Layer 1 — Headline Scorecards", fontsize=12, fontweight="bold")
plt.tight_layout()
plt.savefig("dashboard_charts/01_headline_scorecards.png", dpi=150)
plt.close()

print("=== Headline scorecards ===")
for label, value in scorecards:
    print(f"{label}: {value}")

# ---------- Trends layer ----------
ledger["date"] = ledger["transaction_time"].dt.date
daily = ledger.groupby("date").agg(
    daily_gmv=("amount_inr", "sum"),
    daily_chargebacks=("status", lambda s: (s == "chargeback").sum())
).reset_index()

fig, ax1 = plt.subplots(figsize=(11, 4.5))
ax1.plot(daily["date"], daily["daily_gmv"], color="#0b5fff", marker="o", markersize=3, label="Daily GMV (INR)")
ax1.set_ylabel("Daily GMV (INR)", color="#0b5fff")
ax1.tick_params(axis="x", rotation=45)
ax2 = ax1.twinx()
ax2.bar(daily["date"], daily["daily_chargebacks"], color="crimson", alpha=0.3, label="Daily Chargebacks")
ax2.set_ylabel("Daily Chargeback Count", color="crimson")
plt.title("Layer 2 — Daily GMV vs. Daily Chargebacks (30-day window)")
plt.tight_layout()
plt.savefig("dashboard_charts/02_trends.png", dpi=150)
plt.close()

# ---------- Breakdown layer ----------
by_method = ledger.groupby("payment_method")["amount_inr"].sum().sort_values(ascending=False)
ledger_m = ledger.merge(merchants, on="merchant_id", how="left")
by_category = ledger_m.groupby("category")["amount_inr"].sum().sort_values(ascending=False)

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
axes[0].bar(by_method.index, by_method.values, color="#0b5fff")
axes[0].set_title("GMV by Payment Method")
axes[0].tick_params(axis="x", rotation=30)
axes[1].bar(by_category.index, by_category.values, color="#00a86b")
axes[1].set_title("GMV by Merchant Category")
axes[1].tick_params(axis="x", rotation=45)
plt.suptitle("Layer 3 — Breakdown", fontsize=12, fontweight="bold")
plt.tight_layout()
plt.savefig("dashboard_charts/03_breakdown.png", dpi=150)
plt.close()

# ---------- Details layer: top 10 merchants table, saved as image ----------
merch_stats = ledger_m.groupby(["merchant_id", "merchant_name"]).agg(
    txn_count=("transaction_id", "count"),
    chargebacks=("status", lambda s: (s == "chargeback").sum()),
).reset_index()
merch_stats["chargeback_ratio"] = merch_stats["chargebacks"] / merch_stats["txn_count"]
merch_stats["high_risk_flag"] = merch_stats["chargeback_ratio"] > 0.01
top10 = merch_stats.sort_values("txn_count", ascending=False).head(10).copy()
top10["chargeback_ratio"] = top10["chargeback_ratio"].map(lambda x: f"{x:.1%}")
top10["high_risk_flag"] = top10["high_risk_flag"].map(lambda x: "FLAG" if x else "")

fig, ax = plt.subplots(figsize=(9, 4))
ax.axis("off")
tbl = ax.table(
    cellText=top10[["merchant_name", "txn_count", "chargebacks", "chargeback_ratio", "high_risk_flag"]].values,
    colLabels=["Merchant", "Txn Count", "Chargebacks", "Chargeback Ratio", "High-Risk Flag"],
    loc="center", cellLoc="center"
)
tbl.auto_set_font_size(False)
tbl.set_fontsize(9)
tbl.scale(1, 1.6)
for i, row in enumerate(top10["high_risk_flag"]):
    if row == "FLAG":
        for c in range(5):
            tbl[(i + 1, c)].set_facecolor("#ffcccc")
plt.title("Layer 4 — Top 10 Merchants by Transaction Count (Details)", fontsize=12, fontweight="bold")
plt.tight_layout()
plt.savefig("dashboard_charts/04_details_top_merchants.png", dpi=150)
plt.close()

print("\n=== Top 10 merchants (details layer) ===")
print(top10[["merchant_name", "txn_count", "chargebacks", "chargeback_ratio", "high_risk_flag"]].to_string(index=False))
print("\nAll 4 dashboard charts saved to dashboard_charts/")
