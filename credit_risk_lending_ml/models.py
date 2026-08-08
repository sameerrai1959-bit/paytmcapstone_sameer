"""
Part 2B — Classification models.
Trains Logistic Regression and DecisionTreeClassifier on the identical processed
train/test split, evaluates both, and builds a risk-based pricing table from the
logistic regression's predicted probabilities.
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (confusion_matrix, accuracy_score, precision_score,
                              recall_score, f1_score, roc_curve, roc_auc_score)

train_df = pd.read_csv("train_processed.csv")
test_df = pd.read_csv("test_processed.csv")

feature_cols = [c for c in train_df.columns if c not in ("applicant_id", "default")]
X_train, y_train = train_df[feature_cols], train_df["default"]
X_test, y_test = test_df[feature_cols], test_df["default"]

logreg = LogisticRegression(max_iter=1000, random_state=42)
logreg.fit(X_train, y_train)

tree = DecisionTreeClassifier(random_state=42)
tree.fit(X_train, y_train)

results = {}
roc_data = {}
for name, model in [("Logistic Regression", logreg), ("Decision Tree", tree)]:
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    cm = confusion_matrix(y_test, y_pred)
    auc = roc_auc_score(y_test, y_proba)
    fpr, tpr, _ = roc_curve(y_test, y_proba)
    roc_data[name] = (fpr, tpr, auc)
    results[name] = {
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred, zero_division=0),
        "recall": recall_score(y_test, y_pred, zero_division=0),
        "f1": f1_score(y_test, y_pred, zero_division=0),
        "auc": auc,
        "confusion_matrix": cm.tolist(),
    }

comparison = pd.DataFrame(results).T[["accuracy", "precision", "recall", "f1", "auc"]]
print("=== Model comparison ===")
print(comparison.round(4).to_string())
print("\nConfusion matrices:")
for name, r in results.items():
    print(f"{name}: {r['confusion_matrix']}  (rows=actual[0,1], cols=predicted[0,1])")

comparison.round(4).to_csv("model_comparison.csv")

# ROC curve chart
plt.figure(figsize=(6, 6))
for name, (fpr, tpr, auc) in roc_data.items():
    plt.plot(fpr, tpr, label=f"{name} (AUC={auc:.3f})")
plt.plot([0, 1], [0, 1], "k--", alpha=0.4)
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("ROC Curve — Logistic Regression vs. Decision Tree")
plt.legend()
plt.tight_layout()
plt.savefig("roc_curve.png", dpi=150)
plt.close()

# --- Risk-based pricing table ---
test_df["pred_proba_default"] = logreg.predict_proba(X_test)[:, 1]
test_df["risk_tier"] = pd.qcut(test_df["pred_proba_default"], q=4,
                                labels=["Tier 1 (Lowest Risk)", "Tier 2", "Tier 3",
                                        "Tier 4 (Highest Risk)"])

rate_map = {
    "Tier 1 (Lowest Risk)": "10-12%",
    "Tier 2": "13-16%",
    "Tier 3": "17-22%",
    "Tier 4 (Highest Risk)": "23-30%",
}
pricing = test_df.groupby("risk_tier", observed=True).agg(
    n_applicants=("default", "size"),
    avg_predicted_proba=("pred_proba_default", "mean"),
    actual_default_rate=("default", "mean"),
).reset_index()
pricing["illustrative_interest_rate_pct"] = pricing["risk_tier"].map(rate_map)
print("\n=== Risk-based pricing table ===")
print(pricing.to_string(index=False))
pricing.to_csv("risk_pricing_table.csv", index=False)

is_monotonic = pricing["actual_default_rate"].is_monotonic_increasing
print(f"\nActual default rate monotonically increasing across tiers: {is_monotonic}")

with open("model_metrics_report.md", "w") as f:
    f.write("# Part 2B — Model Comparison & Risk Pricing\n\n")
    f.write("## Metrics comparison\n\n")
    f.write(comparison.round(4).to_markdown())
    f.write("\n\n## Confusion matrices\n\n")
    for name, r in results.items():
        f.write(f"**{name}**: {r['confusion_matrix']} (rows=actual[0,1], cols=predicted[0,1])\n\n")
    f.write("\n## Risk-based pricing table\n\n")
    f.write(pricing.to_markdown(index=False))
    f.write(f"\n\nMonotonically increasing observed default rate across tiers: {is_monotonic}\n")
