"""
Part 2C — Anomaly detection on transaction behaviour using IsolationForest.
Contamination rate is set to match the known injected anomaly proportion
(15 / 265 ~= 5.66%). Recall against the 15 seeded BTXNA* rows is reported as a
ground-truth check.
"""
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

behaviour = pd.read_csv("txn_behaviour.csv")

feature_cols = ["txn_hour", "is_new_device", "txn_amount_inr"]
X = behaviour[feature_cols]

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

contamination_rate = 15 / 265
print(f"Contamination rate used: {contamination_rate:.4f}  (15 seeded anomalies / 265 rows)")

iso = IsolationForest(random_state=42, contamination=contamination_rate)
behaviour["anomaly_flag"] = iso.fit_predict(X_scaled)  # -1 = anomaly, 1 = normal
behaviour["is_seeded_anomaly"] = behaviour["txn_id"].str.startswith("BTXNA")

flagged = behaviour[behaviour["anomaly_flag"] == -1]
seeded = behaviour[behaviour["is_seeded_anomaly"]]
seeded_flagged = seeded[seeded["anomaly_flag"] == -1]

recall = len(seeded_flagged) / len(seeded)
print(f"\nTotal rows flagged as anomalous: {len(flagged)}")
print(f"Seeded anomalies (BTXNA*): {len(seeded)}")
print(f"Seeded anomalies correctly flagged: {len(seeded_flagged)}")
print(f"Recall against seeded ground truth: {recall:.2%}")

behaviour.to_csv("txn_behaviour_scored.csv", index=False)

with open("anomaly_detection_report.md", "w") as f:
    f.write("# Part 2C — Isolation Forest Anomaly Detection\n\n")
    f.write(f"- Contamination rate used: {contamination_rate:.4f} (15/265, matching the "
            f"injected anomaly proportion)\n")
    f.write(f"- Total rows flagged as anomalous: {len(flagged)}\n")
    f.write(f"- Seeded anomalies (BTXNA*): {len(seeded)}\n")
    f.write(f"- Seeded anomalies correctly flagged: {len(seeded_flagged)}\n")
    f.write(f"- **Recall against seeded ground truth: {recall:.2%}**\n\n")
    f.write("## Seeded anomaly detection detail\n\n")
    f.write(seeded[["txn_id", "txn_hour", "is_new_device", "txn_amount_inr",
                     "anomaly_flag"]].to_markdown(index=False))
