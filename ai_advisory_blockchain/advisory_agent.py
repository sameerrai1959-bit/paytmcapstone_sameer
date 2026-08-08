"""
Part 3A — Portfolio advisory agent, built as an explicit think -> act -> observe loop.

MOCK_LLM gating: only the final narrative sentence is LLM-gated. Everything else
(allocation lookup, CAPM math, variance math, escalation decision) is deterministic
and identical regardless of MOCK_LLM.
"""
import os
import math
from stock_universe import STOCK_UNIVERSE, RISK_FREE_RATE, MARKET_RETURN
from investor_profiles import INVESTOR_PROFILES

MOCK_LLM = os.environ.get("MOCK_LLM", "1") == "1"

# Allocation by risk category
ALLOCATION_TABLE = {
    "Conservative": ["PAYBOND", "PAYGOLD", "PAYRETAIL"],
    "Moderate": ["PAYRETAIL", "PAYINFRA", "PAYGOLD"],
    "Aggressive": ["PAYTECH", "PAYFIN", "PAYINFRA"],
}
PAIRWISE_CORRELATION = 0.3
ESCALATION_STD_THRESHOLD = 0.20

def think(investor_profile: dict) -> list:
    """Think stage: decide the ticker allocation for this investor's risk tier."""
    tickers = ALLOCATION_TABLE[investor_profile["risk_tolerance"]]
    return tickers

def get_stock_data(ticker: str) -> dict:
    """Act stage (tool call): simulates an external stock-data API lookup."""
    return STOCK_UNIVERSE[ticker]

def observe_and_decide(tickers: list) -> dict:
    """
    Observe/decide stage: pulls each ticker's data via the tool call, computes
    the equal-weighted (1/3 each) portfolio's CAPM expected return and variance,
    and decides whether to escalate to a human advisor.
    """
    weight = 1 / len(tickers)
    stock_data = {t: get_stock_data(t) for t in tickers}  # the "Act" tool calls

    # CAPM return for each stock
    capm_returns = {
        t: RISK_FREE_RATE + d["beta"] * (MARKET_RETURN - RISK_FREE_RATE)
        for t, d in stock_data.items()
    }
    portfolio_return = sum(weight * r for r in capm_returns.values())

    # Portfolio variance using pairwise covariance
    variance = sum((weight ** 2) * (stock_data[t]["std_dev"] ** 2) for t in tickers)
    for i in range(len(tickers)):
        for j in range(i + 1, len(tickers)):
            ti, tj = tickers[i], tickers[j]
            cov_ij = PAIRWISE_CORRELATION * stock_data[ti]["std_dev"] * stock_data[tj]["std_dev"]
            variance += 2 * weight * weight * cov_ij

    portfolio_std = math.sqrt(variance)
    escalate = portfolio_std > ESCALATION_STD_THRESHOLD

    return {
        "tickers": tickers,
        "weight_per_ticker": weight,
        "capm_returns": capm_returns,
        "portfolio_expected_return": portfolio_return,
        "portfolio_variance": variance,
        "portfolio_std_dev": portfolio_std,
        "escalate": escalate,
    }

def build_narrative(investor_id: str, risk_tolerance: str, decision: dict) -> str:
    """The only MOCK_LLM-gated piece: the final narrative sentence."""
    tickers = decision["tickers"]
    ret = decision["portfolio_expected_return"]
    vol = decision["portfolio_std_dev"]
    if MOCK_LLM:
        return (f"For {risk_tolerance} investor {investor_id}, we recommend an allocation "
                f"across {tickers} with an expected portfolio return of {ret:.1%} and "
                f"volatility of {vol:.1%}.")
    else:

        raise NotImplementedError(
            "MOCK_LLM=0 path is an optional, ungraded extension requiring a live LLM "
            "API key (e.g. Groq free tier); not implemented in the graded baseline."
        )

def run_agent(investor_profile: dict) -> dict:
    tickers = think(investor_profile)                       # Think
    decision = observe_and_decide(tickers)                  # Act (inside) + Observe/decide
    narrative = build_narrative(
        investor_profile["investor_id"], investor_profile["risk_tolerance"], decision
    )
    result = {**investor_profile, **decision, "narrative": narrative}
    if decision["escalate"]:
        result["status_flag"] = "ESCALATED_TO_HUMAN_ADVISOR"
    else:
        result["status_flag"] = "FINALIZED"
    return result

if __name__ == "__main__":
    print(f"MOCK_LLM mode: {MOCK_LLM}\n")
    all_results = []
    for profile in INVESTOR_PROFILES:
        r = run_agent(profile)
        all_results.append(r)
        print(f"--- {r['investor_id']} ({r['risk_tolerance']}) ---")
        print(f"  Allocation: {r['tickers']} (equal-weighted 1/3 each)")
        print(f"  Portfolio expected return (CAPM): {r['portfolio_expected_return']:.4%}")
        print(f"  Portfolio std dev: {r['portfolio_std_dev']:.4%}")
        print(f"  Status: {r['status_flag']}")
        print(f"  Narrative: {r['narrative']}")
        print()

    with open("advisory_agent_run_log.md", "w") as f:
        f.write("# Part 3A — Advisory Agent Run Log (MOCK_LLM=1)\n\n")
        for r in all_results:
            f.write(f"## {r['investor_id']} ({r['risk_tolerance']}, "
                     f"horizon {r['horizon_years']}y, INR {r['investment_amount_inr']:,})\n\n")
            f.write(f"- Allocation: {r['tickers']} (equal-weighted 1/3 each)\n")
            f.write(f"- CAPM returns per ticker: "
                     f"{ {k: f'{v:.4%}' for k, v in r['capm_returns'].items()} }\n")
            f.write(f"- Portfolio expected return: {r['portfolio_expected_return']:.4%}\n")
            f.write(f"- Portfolio variance: {r['portfolio_variance']:.6f}\n")
            f.write(f"- Portfolio std dev: {r['portfolio_std_dev']:.4%}\n")
            f.write(f"- **Status: {r['status_flag']}**\n")
            f.write(f"- Narrative: {r['narrative']}\n\n")
