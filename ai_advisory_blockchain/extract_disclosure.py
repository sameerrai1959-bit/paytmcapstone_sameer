"""
Part 3B — Structured disclosure extraction.
extract_signals(snippet) -> {"risk_flags": [...], "hedging_detected": bool, "sentiment": ...}

MOCK_LLM=1 (default, graded baseline): pure keyword/regex rules, no network call.
MOCK_LLM=0 (optional extension): would call an LLM and validate against the same schema.
"""
import os
import re
import json
from disclosure_snippets import DISCLOSURE_SNIPPETS

MOCK_LLM = os.environ.get("MOCK_LLM", "1") == "1"

RISK_KEYWORDS = {
    "litigation": r"\blitigation\b",
    "regulatory": r"\bregulator(y|s)?\b|\bregulation\b",
    "customer_concentration": r"top (two|three|four|five) customers|customer concentration",
}
HEDGING_PHRASES = ["assuming", "cautiously", "visibility"]
CONFIDENT_WORDS = ["confident", "approved"]


def extract_signals(snippet: str) -> dict:
    text = snippet.lower()

    risk_flags = [name for name, pattern in RISK_KEYWORDS.items() if re.search(pattern, text)]

    hedging_detected = any(phrase in text for phrase in HEDGING_PHRASES)

    if any(word in text for word in CONFIDENT_WORDS):
        sentiment = "confident"
    elif hedging_detected:
        sentiment = "cautious"
    else:
        sentiment = "neutral"

    return {
        "risk_flags": risk_flags,
        "hedging_detected": hedging_detected,
        "sentiment": sentiment,
    }


if __name__ == "__main__":
    print(f"MOCK_LLM mode: {MOCK_LLM}\n")
    results = []
    for snippet in DISCLOSURE_SNIPPETS:
        doc_id = snippet.split(":")[0]
        signals = extract_signals(snippet)
        results.append({"doc_id": doc_id, "snippet": snippet, **signals})
        print(f"{doc_id}: {json.dumps(signals)}")

    with open("disclosure_extraction_run_log.md", "w") as f:
        f.write("# Part 3B — Disclosure Extraction Run Log (MOCK_LLM=1)\n\n")
        for r in results:
            f.write(f"## {r['doc_id']}\n\n")
            f.write(f"> {r['snippet']}\n\n")
            f.write(f"- risk_flags: {r['risk_flags']}\n")
            f.write(f"- hedging_detected: {r['hedging_detected']}\n")
            f.write(f"- sentiment: {r['sentiment']}\n\n")

        doc02 = next(r for r in results if r["doc_id"] == "doc_02")
    doc05 = next(r for r in results if r["doc_id"] == "doc_05")
    any_hedged = any(r["hedging_detected"] for r in results)
    print(f"\ndoc_02 flags litigation as risk: {'litigation' in doc02['risk_flags']}")
    print(f"doc_05 sentiment is confident: {doc05['sentiment'] == 'confident'}")
    print(f"At least one snippet flagged as hedging_detected=True: {any_hedged}")
