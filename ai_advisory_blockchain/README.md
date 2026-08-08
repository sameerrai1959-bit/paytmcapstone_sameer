# Part 3 — Advisory, Valuation & Blockchain Risk

The required runs use `MOCK_LLM=1`. This keeps the project deterministic and means no API key or
network connection is needed.

## How to run

```bash
cd ai_advisory_blockchain
pip install -r requirements.txt
MOCK_LLM=1 python advisory_agent.py
MOCK_LLM=1 python extract_disclosure.py
MOCK_LLM=1 python debate.py
python dcf_calculator.py
```

## Part A — Portfolio advisory

The advisory agent uses the required allocation table:

- Conservative: PAYBOND / PAYGOLD / PAYRETAIL
- Moderate: PAYRETAIL / PAYINFRA / PAYGOLD
- Aggressive: PAYTECH / PAYFIN / PAYINFRA

Each allocation is equally weighted. The CAPM return is calculated from beta, and portfolio
variance uses a pairwise correlation of 0.3.

The recorded results are:

| Investor | Risk | Portfolio return | Portfolio std. dev. | Result |
|---|---|---:|---:|---|
| INV01 | Conservative | 9.20% | 8.44% | Finalized |
| INV02 | Moderate | 11.30% | 12.57% | Finalized |
| INV03 | Aggressive | 15.00% | 20.58% | Human review |
| INV04 | Moderate | 11.30% | 12.57% | Finalized |
| INV05 | Aggressive | 15.00% | 20.58% | Human review |

The escalation rule is portfolio standard deviation above 20%.

## Part B — Disclosure extraction

The extraction function uses the required structured output:

`risk_flags`, `hedging_detected`, and `sentiment`.

The six snippets were processed in local mode. The litigation, customer-concentration and regulatory
phrases were identified as risk flags. The snippets containing "assuming", "cautiously" or
"visibility" were marked as hedging, and the board-approval snippet was classified as confident.

## Part C — Debate

The example uses PAYFIN. The bull, bear and synthesizer outputs use PAYFIN's beta, standard
deviation and analyst expected return from `stock_universe.py`. The recorded transcript is in
`debate_run_log.md`.

## Part D — DCF

The base FCFF is INR 65,000,000. The DCF uses PAYINFRA's beta of 1.10 for the cost of equity,
an after-tax cost of debt of 6.75%, a 70% equity / 30% debt structure, and a 5.00% terminal growth
rate.

The base WACC is 11.545% and the base DCF enterprise value is INR 1,215,924,270. The 3×3 sensitivity
table is included in `dcf_report.md`. The worst-case WACC-minus-growth margin is 4.55 percentage
points, so the required terminal-growth check passes.

For the EV/EBITDA comparison, an illustrative EBITDA of INR 130,000,000 and a 9.5x multiple give
INR 1,235,000,000, which is close to the DCF estimate.

## Part E — Blockchain and crypto risk

See `blockchain_risk_note.md` for the written discussion of stablecoin types, DeFi/DAO governance,
crypto allocation and the T.A.N.G. fraud framework.
