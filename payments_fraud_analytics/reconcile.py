"""
Part 1C — Payment reconciliation engine.
reconcile_payments(ledger_df, gateway_df) compares the internal ledger against the
gateway export and returns four DataFrames describing the discrepancies.
"""
import pandas as pd


def reconcile_payments(ledger_df: pd.DataFrame, gateway_df: pd.DataFrame):
    """
    Returns a 4-tuple of DataFrames:
      missing_in_gateway  - rows present in the ledger but absent from the gateway export
      missing_in_ledger   - rows present in the gateway export but absent from the ledger
      amount_mismatches   - rows present in both, with amount_inr differing
      status_mismatches   - rows present in both, with status differing
    """
    ledger_ids = set(ledger_df["transaction_id"])
    gateway_ids = set(gateway_df["transaction_id"])

    missing_in_gateway = ledger_df[
        ledger_df["transaction_id"].isin(ledger_ids - gateway_ids)
    ].copy()

    missing_in_ledger = gateway_df[
        gateway_df["transaction_id"].isin(gateway_ids - ledger_ids)
    ].copy()

    common_ids = ledger_ids & gateway_ids
    l_common = ledger_df[ledger_df["transaction_id"].isin(common_ids)]
    g_common = gateway_df[gateway_df["transaction_id"].isin(common_ids)]

    merged = pd.merge(
        l_common, g_common, on="transaction_id", suffixes=("_ledger", "_gateway")
    )

    amount_mismatches = merged[
        merged["amount_inr_ledger"] != merged["amount_inr_gateway"]
    ].copy()
    amount_mismatches["amount_diff_inr"] = (
        amount_mismatches["amount_inr_gateway"] - amount_mismatches["amount_inr_ledger"]
    )
    amount_mismatches = amount_mismatches[
        ["transaction_id", "amount_inr_ledger", "amount_inr_gateway", "amount_diff_inr"]
    ]

    status_mismatches = merged[
        merged["status_ledger"] != merged["status_gateway"]
    ][["transaction_id", "status_ledger", "status_gateway"]].copy()

    return missing_in_gateway, missing_in_ledger, amount_mismatches, status_mismatches


if __name__ == "__main__":
    ledger = pd.read_csv("ledger.csv")
    gateway = pd.read_csv("gateway_export.csv")

    missing_in_gateway, missing_in_ledger, amount_mismatches, status_mismatches = (
        reconcile_payments(ledger, gateway)
    )

    n = len(ledger)
    print(f"Ledger rows: {n}")
    print(f"Missing in gateway export : {len(missing_in_gateway):4d}  "
          f"({len(missing_in_gateway)/n:.1%}, expected ~5%)")
    print(f"Missing in ledger (extra) : {len(missing_in_ledger):4d}  "
          f"({len(missing_in_ledger)/n:.1%}, expected ~2%)")
    print(f"Amount mismatches         : {len(amount_mismatches):4d}  "
          f"({len(amount_mismatches)/n:.1%}, expected ~3%)")
    print(f"Status mismatches         : {len(status_mismatches):4d}  "
          f"({len(status_mismatches)/n:.1%}, expected ~2%)")

    with open("reconciliation_report.md", "w") as f:
        f.write("# Part 1C — Reconciliation Report\n\n")
        f.write(f"Ledger rows: {n}\n\n")
        f.write(f"- Missing in gateway export: {len(missing_in_gateway)} "
                f"({len(missing_in_gateway)/n:.1%}, expected ~5%)\n")
        f.write(f"- Missing in ledger (extra in gateway): {len(missing_in_ledger)} "
                f"({len(missing_in_ledger)/n:.1%}, expected ~2%)\n")
        f.write(f"- Amount mismatches: {len(amount_mismatches)} "
                f"({len(amount_mismatches)/n:.1%}, expected ~3%)\n")
        f.write(f"- Status mismatches: {len(status_mismatches)} "
                f"({len(status_mismatches)/n:.1%}, expected ~2%)\n\n")
        f.write("## Sample: amount mismatches\n\n")
        f.write(amount_mismatches.head(10).to_markdown(index=False))
        f.write("\n\n## Sample: status mismatches\n\n")
        f.write(status_mismatches.head(10).to_markdown(index=False))
