# HackQuest Submission — Arbitrum Open House Dubai Online Buildathon

**Project name:** Evidence Verifier

**Tagline:** Score any prediction-market evidence on a public 12-point rubric — only evidence that passes gets attested on Arbitrum, so anyone can verify the score without trusting the agent.

**Track:** DeFi / Developer Tools

---

## The problem

Prediction markets run on evidence, but evidence quality is judged by hand.
When an agent (or a human) submits a fact to support a market position, there is
no shared, checkable standard for "is this actually good evidence?" — and no
way for a third party to verify later what score a piece of evidence earned at
the time it was submitted. Preparing for the Delphi Agent Arena, we scored
60+ evidence drafts by hand, one by one. That process works, but it doesn't
scale and it can't be audited.

## The solution

Evidence Verifier turns that hand-scoring process into a general tool:

1. **A public 12-point rubric.** Every evidence item is scored on 6 criteria
   (0–2 points each): novelty, verifiability, linkage to the market's own
   settlement criteria, hardness of the fact/calculation, single-claim focus,
   and cleanliness (no instructions to the judge, no odds talk). Three criteria
   — novelty, verifiability, settlement linkage — are **veto criteria**: a 0 on
   any of them fails the item no matter the total.
2. **A deterministic scorer.** The rubric is implemented in code
   (`scorer/scorer.py`), with threshold-margin arithmetic (e.g. forecast 59°F
   vs a 58°F bucket floor = +1°F of margin). The same logic is re-implemented
   in the web frontend and verified to agree with the Python scorer item by
   item on all test fixtures.
3. **On-chain attestation on Arbitrum.** Passing evidence (≥10/12, no veto at
   0) is written to the `EvidenceRegistry` contract on Arbitrum Sepolia. The
   ≥10 gate is enforced **by the contract itself** — a sub-threshold score
   reverts. The chain stores only the evidence hash, score, market and
   direction: no funds, no betting, no market-making. After that, anyone can
   check on Arbiscan that a given evidence item earned its score at submission
   time, without trusting the agent that wrote it.

Why Arbitrum: attestation is small, frequent writes — exactly the workload
Arbitrum's low fees are for — and the contract needs no oracle and holds no
funds, so the EVM tooling and block explorer make verification trivial for
anyone.

## Live on Arbitrum Sepolia

- **Contract:** [0x5C59A241DA680990e256652A58D683cb007a87b7](https://sepolia.arbiscan.io/address/0x5C59A241DA680990e256652A58D683cb007a87b7)
- **Deploy tx:** [0x621ceb59df57ba004889c6cfd96e3f27f976ec164e6279ac192cd5ba403475c0](https://sepolia.arbiscan.io/tx/0x621ceb59df57ba004889c6cfd96e3f27f976ec164e6279ac192cd5ba403475c0)
- **First real attestation** (Central Park Dec 4 low-temperature evidence,
  scored 11/12, direction No): [0xad63fc275c154c1f03c29ffa2d459b688f80e20f96d07f571f40540891507766](https://sepolia.arbiscan.io/tx/0xad63fc275c154c1f03c29ffa2d459b688f80e20f96d07f571f40540891507766)

## Proof it generalises — a real Polymarket case

The rubric is not Delphi-specific. We ran it on a live Polymarket market,
"Highest temperature in NYC on December 4?" (event 1493914, settled by KLGA
METAR data). Using the National Weather Service forecast issued
2026-12-03 10:10 UTC (Dec 4 high of 59°F, inside the 58–59°F bucket), the
evidence scored **11/12 and passed**. Full write-up and raw source data
(Gamma API event JSON, NWS forecast JSON/CSV) are in `demo/` in the repo.

The scorer's own test suite uses two real, hand-scored evidence drafts as
fixtures and reproduces their human scores exactly (11/12 each); an
opinion-only counterexample scores 0 on all three veto criteria and fails, as
it should.

## Tech stack

- Solidity 0.8.24 — `EvidenceRegistry` attestation contract (score gate +
  duplicate protection, zero funds)
- Python 3 (stdlib only) — reference scorer + test suite
- Vanilla HTML/JS — single-file frontend, scoring logic verified against the
  Python implementation
- ethers.js — deployment script
- Arbitrum Sepolia (chain 421614)

## Links

- **Code:** https://github.com/fengxiao688/arbitrum-evidence-verifier
- **Contract (Arbiscan):** https://sepolia.arbiscan.io/address/0x5C59A241DA680990e256652A58D683cb007a87b7
- **Demo video:** _to be added — recording on 2026-12-04_

## Honest scope notes

- Deployed on Arbitrum Sepolia testnet for the buildathon; the contract is
  network-agnostic and can be redeployed to Arbitrum One unchanged.
- The frontend scores locally in the browser; attestations shown are the real
  transactions linked above.
- The rubric comes from a real workflow (60+ evidence drafts scored by hand
  for another competition) — it was battle-tested before it was turned into
  this tool, not invented for this demo.
