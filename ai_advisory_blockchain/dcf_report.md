# Part 3D — DCF Valuation Report

- Base FCFF: INR 65,000,000
- Cost of equity (CAPM, beta=1.1 from PAYINFRA): 13.6000%
- After-tax cost of debt: 6.7500%
- WACC (70%E/30%D): 11.5450%
- Terminal growth: 5.00%
- Enterprise value (DCF, base case): INR 1,215,924,270

## 3x3 Sensitivity grid (Enterprise Value, INR)

|             |    g 4.00% |    g 5.00% |    g 6.00% |
|:------------|-----------:|-----------:|-----------:|
| WACC 10.55% | 1232284341 | 1437048542 | 1731836989 |
| WACC 11.55% | 1067417744 | 1215924270 | 1417930048 |
| WACC 12.54% |  941174965 | 1053450553 | 1199981252 |

Worst-case WACC-minus-growth margin: 4.55% (required >= 1.00%) — self-check passed.

## EV/EBITDA cross-check

- Illustrative EBITDA: INR 130,000,000
- Illustrative multiple: 9.5x
- EV/EBITDA implied value: INR 1,235,000,000
- DCF value is -1.5% vs. the EV/EBITDA cross-check.

The DCF and the EV/EBITDA multiple approach broadly agree (within a double-digit percentage of each other), which is reassuring since they are built from entirely independent assumptions — one from a forward FCFF projection and a WACC discount, the other from a single point-in-time earnings multiple. The DCF is more sensitive to the terminal-growth and WACC assumptions (as the sensitivity grid shows), while the multiple approach is more sensitive to whichever comparable multiple is chosen; in practice both would be shown to a valuation committee side by side rather than picking one.
