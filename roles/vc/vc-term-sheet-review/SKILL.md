---
name: vc-term-sheet-review
description: "Review a venture term sheet clause by clause from the investor or founder side: valuation and option pool, liquidation preference, anti-dilution, dividends, pay-to-play, board, protective provisions, drag-along, pro rata, information rights, ROFR and co-sale, founder vesting, no-shop. Rates each against market norms, models the economics and ranks what to negotiate. Use for 'review this term sheet', 'is this market', or before a negotiation on a priced round."
---

# Term sheet review

> Workflow and the clause guide in `references/clause-analysis.md` are adapted from the term-sheet-review skill in skala-io/legal-skills by Skala Inc. (Apache-2.0, commit c016257). Changes: workflow rewritten, the upstream market-standards file replaced with `references/market-norms.md` (written for this repository without unverified statistics), economics modelling and leaver terms added, style edited. See NOTICE and ATTRIBUTION.md.

A term sheet is mostly non-binding, but its economics and control terms usually survive into the final documents. Reviewing it well means turning each clause into money (who gets what at which exit) and control (who decides what), then picking the few points worth spending negotiating capital on.

Not legal, tax or investment advice. Final documents must be reviewed by qualified counsel in the governing jurisdiction.

## Initial questions

1. Which side: investor, founder, or an operator joining with equity (route the last to `negotiation-cofounder-equity`)?
2. Stage: pre-seed, seed, Series A, later? For Series B and later, say that norms differ and recommend experienced later-stage counsel, then proceed if asked.
3. Governing law and document style: US (NVCA style charter and agreements) or UK, ADGM or DIFC style articles and shareholders' agreement?

## Workflow

1. Extract every clause into the analysis table.
2. For each clause: what it says, the norm ([references/market-norms.md](references/market-norms.md)), the rating, the impact on the user's side, and a negotiation note. Detailed guidance per clause: [references/clause-analysis.md](references/clause-analysis.md).
3. Model the economics. Use `vc-cap-table-dilution` for the full cap table, or `offer_compare.py` in `negotiation-preparation` to compare offers on effective pre-money and proceeds to common at three exit values.
4. Rank negotiation priorities by (money or control at stake) x (likelihood the other side moves). Three priorities at most; the rest are trades.
5. Hand the ranked list to `negotiation-orchestrator`.

## Clause order

Economics: valuation and option pool, liquidation preference, dividends, anti-dilution, pay-to-play, redemption.
Control: board, protective provisions, drag-along, voting.
Other: pro rata, information rights, registration rights, ROFR and co-sale, founder vesting and acceleration, no-shop, conditions, expenses.

## Decision rules

- The pool shuffle is a price term. Quote effective pre-money = headline pre-money minus the value of new pool shares created before the round.
- Participation, multiples above 1x, cumulative dividends and full ratchets are economic terms. Show their cost at a modest exit, where they bite hardest.
- A clause rated strongly investor-leaning at seed is raised in every case, even if not among the top three.
- Founder side: give on information rights and reasonable protective provisions before giving on board control or economics.
- Investor side: insist on accurate capitalisation (all SAFEs, notes, promised equity included) before negotiating price.

## Output template

```
TERM SHEET REVIEW: <company>, <round>, reviewing as <side>, <date>
Overall character (two sentences)
| # | Clause | Term | Norm | Rating | Impact | Note |
Economics: effective pre-money; ownership after; proceeds to common at bear / base / bull exits
Top three negotiation priorities, with the ask and the fallback
Red flags (terms far outside norms)
Questions for counsel
```

See [examples/term-sheet-worked-example.md](examples/term-sheet-worked-example.md).
