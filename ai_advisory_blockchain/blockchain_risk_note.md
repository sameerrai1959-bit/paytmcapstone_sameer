# Blockchain & Crypto Risk Note — "Paytm Crypto Insights" Watchlist

## 1. Stablecoin type and DeFi/DAO governance risk

If Paytm ever builds something like a "Crypto Insights" watchlist, the first thing it has to get
right is not lumping every stablecoin together. There's a real difference between a
fiat-collateralized stablecoin (backed 1:1, in theory, by cash or cash-equivalents sitting with
some custodian) and an algorithmic one (which tries to hold its peg through on-chain incentives
instead of an actual redeemable reserve). A fiat-backed coin's main risk is basically "does the
issuer actually have what they say they have, and can I redeem," while an algorithmic coin can
lose its peg suddenly and not come back, since there's no reserve underneath it. We've seen this
happen before. If a watchlist just shows every "stablecoin" with the same flat $1.00 price and
no context, a retail user is going to assume "stablecoin = safe," and that's just not true.

The second thing worth getting right is tokenomics and DAO governance risk, and this applies to
basically any token on the list, not just stablecoins. How concentrated is ownership — is it a
handful of wallets that can outvote everyone else in a supposed "decentralized" governance vote?
Does the protocol have a track record of actually shipping what its governance votes on? Is
there an admin key or multisig that lets a small group override the DAO anyway if things go
sideways? None of this shows up on a price chart, which is what most watchlist UIs default to.
Building this feature responsibly means actually sourcing governance/concentration data, not
just pulling a price feed and calling it done.

## 2. Should Paytm Money recommend crypto as an asset class?

Standard portfolio theory (the CAPM-style framework this capstone uses elsewhere) optimizes on
expected return, volatility, and correlation with the rest of the portfolio — and crypto is
awkward on more or less all three fronts at once. There's no intrinsic cash flow: no dividends,
no earnings to discount back to a present value the way you can with a stock, so its "expected
return" is really just a bet that someone else will want to buy it for more later. The return
distribution is also heavy-tailed and positively skewed — most of the long-run gain tends to
come from a handful of extreme up-moves, and mean-variance optimization doesn't really know
what to do with that. The low/negative correlation with stocks and bonds that gets quoted a lot
is real, but unstable — it's tended to rise during actual market stress, which is exactly the
moment you'd want an uncorrelated asset to be doing its job. Add survivorship bias (the coins
still around today are the ones that didn't go to zero, so historical return numbers are
flattered) and transaction/custody costs still higher than a listed stock, and the
CAPM-consistent answer is that crypto doesn't earn a place in an optimized core portfolio at any
real weight.

**My recommendation: cap it at 2%, and only as a clearly separate, opt-in "satellite" sleeve —
never blended into a Paytm Money default or recommended core portfolio.** I'm not saying zero,
because a small, capped position lets a curious retail investor actually get exposure without
that exposure being able to meaningfully wreck their financial plan — if a 2% position goes to
zero, that's a 2% loss on the whole portfolio, which stings but isn't catastrophic. Realistically
a lot of retail users are going to hold some crypto whether or not Paytm Money recommends it, so
a hard zero mostly just pushes that behavior somewhere with none of the guardrails. Past roughly
2-3% though, the position starts actually moving the portfolio's overall risk profile in a way
that's hard to justify given everything above, so the cap needs to be enforced by the product
itself, not just mentioned in a disclosure nobody reads.

## 3. T.A.N.G. fraud framework — which vectors matter most here

Applying Temptation / Authority / Need / Greed to a platform that's UPI + wallet + lending +
wealth all in one, I think the two vectors that matter most are:

**Greed** — fake "guaranteed high return" or "crypto doubling" schemes that get someone to send
money via UPI or wallet transfer. This is a bigger deal on Paytm specifically because it runs a
real advisory product too, so a scammer impersonating that feature borrows a lot of credibility.
The defense here is real-time, velocity-based transaction monitoring — flag a sudden first-time
large transfer to a brand-new payee (especially one matching known mule-account patterns) and
hold it or force step-up authentication before it goes through, rather than catching it after
the fact.

**Authority** — someone impersonating bank/Paytm support or law enforcement, pressuring a victim
into an "urgent verification" transfer, or talking them into reading out an OTP or UPI PIN over
the phone. This is probably still the single most common fraud pattern on Indian payment apps,
partly because it piggybacks on how legitimate support actually contacts people. The defense I'd
point to is OTP-sharing-context detection — flagging an OTP entry right after a call from an
unrecognized number, combined with a hard platform rule that support will never ask a customer
to read out or type in an OTP/PIN. That second part matters because it makes any such request
unambiguously fraudulent rather than just "a bit suspicious."
