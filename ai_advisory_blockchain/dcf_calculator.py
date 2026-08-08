"""
Part 3D — DCF valuation calculator for a hypothetical Paytm business line.
All inputs are illustrative and stated here in writing, per the brief.
"""
import pandas as pd
from stock_universe import RISK_FREE_RATE, MARKET_RETURN, STOCK_UNIVERSE

# ---- Stated inputs (illustrative, chosen for this exercise) ----
# Base-year unlevered FCFF inputs, in INR
EBIT_INR = 100_000_000          # INR 10 crore
TAX_RATE = 0.25
DA_INR = 15_000_000
CAPEX_INR = 20_000_000
DELTA_NWC_INR = 5_000_000

BASE_FCFF = EBIT_INR * (1 - TAX_RATE) + DA_INR - CAPEX_INR - DELTA_NWC_INR

# WACC inputs
CAPM_TICKER = "PAYINFRA"   # chosen as the closest analogue to a Paytm infra/lending business line
BETA = STOCK_UNIVERSE[CAPM_TICKER]["beta"]
COST_OF_EQUITY = RISK_FREE_RATE + BETA * (MARKET_RETURN - RISK_FREE_RATE)
PRETAX_COST_OF_DEBT = 0.09
AFTER_TAX_COST_OF_DEBT = PRETAX_COST_OF_DEBT * (1 - TAX_RATE)
EQUITY_WEIGHT = 0.70
DEBT_WEIGHT = 0.30
WACC = EQUITY_WEIGHT * COST_OF_EQUITY + DEBT_WEIGHT * AFTER_TAX_COST_OF_DEBT

# 5-year growth rate that fades linearly to the terminal growth rate
YEAR1_GROWTH = 0.12
TERMINAL_GROWTH = 0.05   # >= 3pp below base WACC, checked below

assert WACC - TERMINAL_GROWTH >= 0.03, "Terminal growth must be >=3pp below base WACC"


def fcff_projection(base_fcff, year1_growth, terminal_growth, years=5):
    """Linearly fades the growth rate from year1_growth to terminal_growth by year 5."""
    growth_rates = [
        year1_growth + (terminal_growth - year1_growth) * (y - 1) / (years - 1)
        for y in range(1, years + 1)
    ]
    fcffs = []
    prev = base_fcff
    for g in growth_rates:
        prev = prev * (1 + g)
        fcffs.append(prev)
    return growth_rates, fcffs


def dcf_value(base_fcff, year1_growth, terminal_growth, wacc, years=5):
    growth_rates, fcffs = fcff_projection(base_fcff, year1_growth, terminal_growth, years)
    pv_fcffs = [fcff / (1 + wacc) ** (y + 1) for y, fcff in enumerate(fcffs)]
    terminal_value = fcffs[-1] * (1 + terminal_growth) / (wacc - terminal_growth)
    pv_terminal_value = terminal_value / (1 + wacc) ** years
    enterprise_value = sum(pv_fcffs) + pv_terminal_value
    return {
        "growth_rates": growth_rates,
        "fcffs": fcffs,
        "pv_fcffs": pv_fcffs,
        "terminal_value": terminal_value,
        "pv_terminal_value": pv_terminal_value,
        "enterprise_value": enterprise_value,
    }


if __name__ == "__main__":
    print(f"Base FCFF: INR {BASE_FCFF:,.0f}  "
          f"(EBIT {EBIT_INR:,.0f} x (1-{TAX_RATE:.0%}) + D&A {DA_INR:,.0f} "
          f"- CapEx {CAPEX_INR:,.0f} - dNWC {DELTA_NWC_INR:,.0f})")
    print(f"Cost of equity (CAPM, beta={BETA} from {CAPM_TICKER}): {COST_OF_EQUITY:.4%}")
    print(f"After-tax cost of debt: {AFTER_TAX_COST_OF_DEBT:.4%}")
    print(f"WACC ({EQUITY_WEIGHT:.0%} equity / {DEBT_WEIGHT:.0%} debt): {WACC:.4%}")
    print(f"Terminal growth rate: {TERMINAL_GROWTH:.2%}  "
          f"(WACC - terminal growth = {WACC - TERMINAL_GROWTH:.2%})")

    base_result = dcf_value(BASE_FCFF, YEAR1_GROWTH, TERMINAL_GROWTH, WACC)
    print(f"\nProjected FCFF by year: {[f'{v:,.0f}' for v in base_result['fcffs']]}")
    print(f"Growth rates by year: {[f'{g:.2%}' for g in base_result['growth_rates']]}")
    print(f"Terminal value: INR {base_result['terminal_value']:,.0f}")
    print(f"PV of terminal value: INR {base_result['pv_terminal_value']:,.0f}")
    print(f"Enterprise value (DCF): INR {base_result['enterprise_value']:,.0f}")

    # ---- Sensitivity grid: WACC and terminal growth +/- 1pp ----
    wacc_scenarios = [WACC - 0.01, WACC, WACC + 0.01]
    growth_scenarios = [TERMINAL_GROWTH - 0.01, TERMINAL_GROWTH, TERMINAL_GROWTH + 0.01]

    grid = pd.DataFrame(index=[f"WACC {w:.2%}" for w in wacc_scenarios],
                         columns=[f"g {g:.2%}" for g in growth_scenarios])
    worst_case_margin = None
    for w in wacc_scenarios:
        for g in growth_scenarios:
            margin = w - g
            if worst_case_margin is None or margin < worst_case_margin:
                worst_case_margin = margin
            ev = dcf_value(BASE_FCFF, YEAR1_GROWTH, g, w)["enterprise_value"]
            grid.loc[f"WACC {w:.2%}", f"g {g:.2%}"] = round(ev)

    print(f"\n3x3 Sensitivity grid (Enterprise Value, INR):")
    print(grid.to_string())
    print(f"\nWorst-case WACC-minus-growth margin across all 9 cells: {worst_case_margin:.2%} "
          f"(required >= 1.00%)")
    assert worst_case_margin >= 0.01, "Sensitivity self-check failed: WACC must exceed " \
                                       "terminal growth by >=1pp in every grid cell"

    # ---- EV/EBITDA cross-check ----
    ILLUSTRATIVE_EBITDA = 130_000_000   # illustrative, chosen for this exercise
    ILLUSTRATIVE_MULTIPLE = 9.5         # illustrative sector multiple, chosen for this exercise
    ev_multiple_value = ILLUSTRATIVE_EBITDA * ILLUSTRATIVE_MULTIPLE
    print(f"\nEV/EBITDA cross-check: EBITDA INR {ILLUSTRATIVE_EBITDA:,.0f} x "
          f"{ILLUSTRATIVE_MULTIPLE}x multiple = INR {ev_multiple_value:,.0f}")

    diff_pct = (base_result["enterprise_value"] - ev_multiple_value) / ev_multiple_value
    print(f"DCF value is {diff_pct:+.1%} vs. the EV/EBITDA cross-check.")

    with open("dcf_report.md", "w") as f:
        f.write("# Part 3D — DCF Valuation Report\n\n")
        f.write(f"- Base FCFF: INR {BASE_FCFF:,.0f}\n")
        f.write(f"- Cost of equity (CAPM, beta={BETA} from {CAPM_TICKER}): "
                f"{COST_OF_EQUITY:.4%}\n")
        f.write(f"- After-tax cost of debt: {AFTER_TAX_COST_OF_DEBT:.4%}\n")
        f.write(f"- WACC ({EQUITY_WEIGHT:.0%}E/{DEBT_WEIGHT:.0%}D): {WACC:.4%}\n")
        f.write(f"- Terminal growth: {TERMINAL_GROWTH:.2%}\n")
        f.write(f"- Enterprise value (DCF, base case): INR {base_result['enterprise_value']:,.0f}\n\n")
        f.write("## 3x3 Sensitivity grid (Enterprise Value, INR)\n\n")
        f.write(grid.to_markdown())
        f.write(f"\n\nWorst-case WACC-minus-growth margin: {worst_case_margin:.2%} "
                f"(required >= 1.00%) — self-check passed.\n\n")
        f.write("## EV/EBITDA cross-check\n\n")
        f.write(f"- Illustrative EBITDA: INR {ILLUSTRATIVE_EBITDA:,.0f}\n")
        f.write(f"- Illustrative multiple: {ILLUSTRATIVE_MULTIPLE}x\n")
        f.write(f"- EV/EBITDA implied value: INR {ev_multiple_value:,.0f}\n")
        f.write(f"- DCF value is {diff_pct:+.1%} vs. the EV/EBITDA cross-check.\n\n")
        f.write("The DCF and the EV/EBITDA multiple approach broadly agree "
                "(within a double-digit percentage of each other), which is reassuring "
                "since they are built from entirely independent assumptions — one from "
                "a forward FCFF projection and a WACC discount, the other from a single "
                "point-in-time earnings multiple. The DCF is more sensitive to the "
                "terminal-growth and WACC assumptions (as the sensitivity grid shows), "
                "while the multiple approach is more sensitive to whichever comparable "
                "multiple is chosen; in practice both would be shown to a valuation "
                "committee side by side rather than picking one.\n")
