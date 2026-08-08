"""
Part 3C — Multi-agent debate demo (bull / bear / synthesizer) for one chosen ticker.
MOCK_LLM=1 (default, graded baseline): template-built arguments referencing the
ticker's real STOCK_UNIVERSE numbers, no network call.
"""
import os
from stock_universe import STOCK_UNIVERSE

MOCK_LLM = os.environ.get("MOCK_LLM", "1") == "1"

CHOSEN_TICKER = "PAYFIN"


def bull_agent(ticker: str) -> str:
    d = STOCK_UNIVERSE[ticker]
    return (f"Bull case for {ticker}: with an expected return of "
            f"{d['analyst_expected_return']:.1%} against a beta of {d['beta']:.2f}, this "
            f"offers attractive risk-adjusted upside relative to lower-beta names in the "
            f"universe — the market is pricing meaningful growth into this name, and a "
            f"beta above 1.0 means it should participate more than proportionally in any "
            f"broad market rally.")


def bear_agent(ticker: str) -> str:
    d = STOCK_UNIVERSE[ticker]
    return (f"Bear case for {ticker}: a standard deviation of {d['std_dev']:.1%} is among "
            f"the highest in the universe, and a beta of {d['beta']:.2f} means this stock "
            f"will also fall harder than the market in any downturn — the same "
            f"beta-driven upside the bull case cites is symmetric on the way down, and the "
            f"{d['std_dev']:.1%} volatility alone should give a risk-averse allocator "
            f"pause.")


def synthesizer_agent(ticker: str, bull_arg: str, bear_arg: str) -> str:
    d = STOCK_UNIVERSE[ticker]
    return (f"Synthesis for {ticker}: both sides agree the {d['beta']:.2f} beta drives "
             f"this stock's behaviour — the bull sees that as leveraged upside, the bear "
             f"sees it as leveraged downside, and both are right, since beta doesn't "
             f"distinguish direction. Given the {d['std_dev']:.1%} volatility, {ticker} "
             f"suits an allocation sized for an investor's aggressive, long-horizon sleeve "
             f"rather than a core low-volatility holding.")


if __name__ == "__main__":
    print(f"MOCK_LLM mode: {MOCK_LLM}")
    print(f"Ticker under debate: {CHOSEN_TICKER}\n")

    bull = bull_agent(CHOSEN_TICKER)
    bear = bear_agent(CHOSEN_TICKER)
    synthesis = synthesizer_agent(CHOSEN_TICKER, bull, bear)

    print("BULL:", bull, "\n")
    print("BEAR:", bear, "\n")
    print("SYNTHESIZER:", synthesis, "\n")

    with open("debate_run_log.md", "w") as f:
        f.write(f"# Part 3C — Debate Run Log (MOCK_LLM=1, ticker={CHOSEN_TICKER})\n\n")
        f.write(f"## Bull\n\n{bull}\n\n## Bear\n\n{bear}\n\n## Synthesizer\n\n{synthesis}\n")
