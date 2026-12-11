---
name: pipeline-investor-readiness
description: "Diagnose whether a company (or a fund manager) is ready to raise: scores evidence of traction, team, market, product, financials, legal hygiene, materials and process readiness against the stage, lists the gaps that would kill a raise, and gives a go, fix-first or not-yet call with a dated plan. Use before starting a raise, when a raise is stalling, or when an adviser is asked whether a founder should go out now."
---

# Investor readiness diagnostic

The most expensive fundraising mistake is going out too early: investors who pass rarely look again within the same round. This diagnostic scores readiness against what investors at the target stage typically expect, and turns gaps into a dated plan.

Not financial, investment, tax or legal advice.

## Inputs

- Stage and target raise (amount, instrument, valuation or cap expectation).
- Current metrics with sources, the financial model, the cap table, the deck if one exists.
- Corporate documents index (or what is missing).

## Scoring

Score each area 0 to 3 against the stage expectations in [references/stage-expectations.md](references/stage-expectations.md). 0 = missing, 1 = weak, 2 = adequate, 3 = strong. Every score cites evidence.

| Area | What is tested |
|---|---|
| Traction | Revenue or usage, growth, retention, against stage expectations |
| Team | Founder-market fit, completeness for the next 18 months, commitment |
| Market | Bottom-up size, dated why-now, wedge segment |
| Product | Shipped, used, differentiated; roadmap credibility |
| Financials | Model ties to actuals; runway; use of funds reaches a milestone |
| Legal hygiene | Clean cap table, IP assigned, entity fit for investment, no unresolved disputes |
| Materials | Deck, one-pager, model, data room index |
| Process | Target list, intro paths, timeline, owner time freed |

### Recompute before you cite

Any metric the founder reports (monthly growth, runway, burn, retention, pipeline totals) is recomputed from base figures before it is scored.

- Derived numbers (totals, per-month or per-year figures, percentages, ownership, runway, multiples, conversion rates, anything a note or the other side presents as the result of a calculation) must be recomputed from the base inputs before they are used or repeated. Never copy a derived figure from notes, a deck or a prior memo.
- Show the formula and inputs next to the result, for example "recomputed: 1.8M / 24 months = 75k per month".
- Tag each derived number with exactly one of: `[recomputed]` (we calculated it from base inputs, formula shown), `[claim: not recomputed]` (stated by the other side or in notes, base inputs missing), or `[mismatch: source says X, recomputed Y]` (do not use X; use Y and flag the discrepancy).
- If base inputs are missing write "not provided"; never back-fill.
- Fictional mini example: a note says "USD 1.8M over 24 months = 45k per month"; recomputed 1.8M / 24 = 75k per month, so the tag is [mismatch: source says 45k, recomputed 75k].

## Decision rules

- Any 0 in traction, team, legal hygiene or financials: **FIX FIRST**.
- Total below 14 of 24: **NOT YET**, with a plan to the next milestone.
- Total 14 to 18 with no zeros: **GO** to a narrow first batch of best-fit investors to test the story, then decide on the wider batch.
- Total above 18 with no score below 2: **GO**.
- Runway under six months at the start of a raise changes the plan: secure a bridge or cut burn before outreach.

## Output template

```
READINESS: <company>, <stage>, <date>
Score table with evidence
Total: x / 24.  Call: GO / GO (narrow batch) / FIX FIRST / NOT YET
Gaps that would kill the raise (ranked) and the fix, owner, date
Plan: weeks to ready, milestones, decision date
Checklist: Every derived number is tagged [recomputed], [claim: not recomputed] or [mismatch]
```

See [examples/readiness-worked-example.md](examples/readiness-worked-example.md).
