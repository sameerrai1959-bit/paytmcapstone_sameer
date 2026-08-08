"""
Part 2A — EDA and preprocessing.

Order matters here (this is graded explicitly):
  1. Engineer is_thin_file directly from the raw data (no imputation yet).
  2. Stratified train/test split (random_state=42).
  3. Compute the credit_bureau_score median from the TRAINING split only, and use
     that single value to fill missing scores in both splits.
  4. Encode employment_type.
  5. Scale numeric features with StandardScaler fit on the training split only.
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

df = pd.read_csv("credit_applicants.csv")

default_rate = df["default"].mean()
missing_pct = df["credit_bureau_score"].isna().mean()
print(f"Measured default rate: {default_rate:.2%}  (rows: {len(df)})")
print(f"Missing credit_bureau_score: {missing_pct:.2%}  "
      f"({df['credit_bureau_score'].isna().sum()} of {len(df)} rows)")

# Create the thin-file flag before imputation
df["is_thin_file"] = df["credit_bureau_score"].isna().astype(int)

# Stratified train/test split
# Keep the default-rate mix similar in train and test.

train_df, test_df = train_test_split(
    df, test_size=0.25, stratify=df["default"], random_state=42
)
print(f"\nTrain rows: {len(train_df)}  Test rows: {len(test_df)}")
print(f"Train default rate: {train_df['default'].mean():.2%}  "
      f"Test default rate: {test_df['default'].mean():.2%}")

# Fill missing bureau scores using the training median





train_median = train_df["credit_bureau_score"].median()
print(f"\nTraining-split median credit_bureau_score used for imputation: {train_median:.1f}")

train_df = train_df.copy()
test_df = test_df.copy()
train_df["credit_bureau_score"] = train_df["credit_bureau_score"].fillna(train_median)
test_df["credit_bureau_score"] = test_df["credit_bureau_score"].fillna(train_median)

# One-hot encode employment type



train_df = pd.get_dummies(train_df, columns=["employment_type"], prefix="emp")
test_df = pd.get_dummies(test_df, columns=["employment_type"], prefix="emp")

train_df, test_df = train_df.align(test_df, join="left", axis=1, fill_value=0)
test_df["default"] = test_df["default"].astype(int)  # align() can upcast to float

# Scale numeric features using the training fit
numeric_cols = ["age", "monthly_income_inr", "existing_loans_count",
                 "credit_utilization_ratio", "upi_monthly_inflow_inr",
                 "bounced_payments_count", "credit_bureau_score"]
scaler = StandardScaler()
train_df[numeric_cols] = scaler.fit_transform(train_df[numeric_cols])
test_df[numeric_cols] = scaler.transform(test_df[numeric_cols])

train_df.to_csv("train_processed.csv", index=False)
test_df.to_csv("test_processed.csv", index=False)

print("\nProcessed train/test splits written: train_processed.csv, test_processed.csv")
print("Train columns:", list(train_df.columns))
