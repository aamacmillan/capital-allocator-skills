---
name: vc-deal-screen
description: "Evidence-first screen of a startup investment, raise or co-founder offer: criteria fit, an evidence ledger that tags every claim, a red-flag kill-shot hunt by severity, fund maths on the cheque, a pre-mortem, and a FUND / TRACK / PASS verdict with the real reason and the courteous version. Use when a deck, intro or memo arrives and a decision is needed on whether to spend diligence time, or when asked to red-team a pitch."
---

# Deal screen

The screen decides whether a company earns diligence time. Its posture is fixed: the deal is a PASS until the evidence says otherwise. The job is to find the reason it fails before money, time or reputation is spent, and to say so clearly.

Not financial, investment, tax or legal advice.

## Inputs

- Deck, memo, data room extract or intro note.
- Fund criteria: stage, cheque, ownership target, sectors, geographies, exclusions. Ask once if unknown, then reuse.
- Round terms if known: amount, instrument, valuation or cap, lead.

## Workflow

### Step 1: Extract facts into the evidence ledger

Record each material statement with `[verified | claim | assumption | recomputed] · source · as-of date`. Claim = stated by the counterparty (founder, manager, company); recomputed = our own calculation from base inputs. Cover: what the company does (one sentence), customer and buyer, traction (revenue, growth, retention, pipeline), unit economics, team, round terms, use of funds, competition. Missing items are written "not provided".

### Step 2: Criteria fit

| Criterion | Fund requirement | Company | Fit |
|---|---|---|---|
| Stage | | | |
| Cheque and ownership achievable | | | |
| Sector and thesis | | | |
| Geography and structure | | | |
| Traction band | | | |
| Valuation or cap vs stage | | | |
| Exclusions | | | |

A hard-criteria miss ends the screen with a courteous PASS.

### Step 3: Kill-shot hunt

Work through [references/red-flags.md](references/red-flags.md) category by category. For each hit: flag, evidence, severity (DK deal-killer, PC price-chip, M manageable), and the cheapest test that would clear it. Stop early if a deal-killer is confirmed. Rank by severity, then by cost to test.

### Step 4: Fund maths on the cheque

Compute, do not gesture:
- Entry ownership = cheque / post-money (SAFE: cheque / post-money cap, before the round's dilution).
- Ownership at exit after modelled dilution. Rule of thumb if no plan exists: each later priced round dilutes 15% to 25%; state the assumption. For a real model use `vc-cap-table-dilution`.
- Exit value needed for the cheque to return the fund: fund size / ownership at exit.
- Is that exit value plausible for this market? Cite comparable exits with dates, or say none are available.

#### Recompute before you cite

- Derived numbers (totals, per-month or per-year figures, percentages, ownership, runway, multiples, conversion rates, anything a note or the other side presents as the result of a calculation) must be recomputed from the base inputs before they are used or repeated. Never copy a derived figure from notes, a deck or a prior memo.
- Show the formula and inputs next to the result, for example "recomputed: 1.8M / 24 months = 75k per month".
- Tag each derived number with exactly one of: `[recomputed]` (we calculated it from base inputs, formula shown), `[claim: not recomputed]` (stated by the other side or in notes, base inputs missing), or `[mismatch: source says X, recomputed Y]` (do not use X; use Y and flag the discrepancy).
- If base inputs are missing write "not provided"; never back-fill.
- Fictional mini example: a note says "USD 1.8M over 24 months = 45k per month"; recomputed 1.8M / 24 = 75k per month, so the tag is [mismatch: source says 45k, recomputed 75k].

### Step 5: Pre-mortem

Three most likely ways this goes to zero, each with a leading indicator and the date by which it would show.

### Step 6: Verdict

- **FUND**: proceed to diligence with a term sheet path; list what diligence must confirm.
- **TRACK**: name the milestone and date that would reopen it.
- **PASS**: the real reason, and separately the courteous version for the founder.
- Add "what we would need to believe": three testable statements.

## Decision rules

- Every derived number is tagged [recomputed], [claim: not recomputed] or [mismatch].
- Never soften a deal-killer to protect a relationship. Put relationship considerations on a separate line.
- Never invent traction, market size, valuations or comparables.
- If the exit needed to return the fund exceeds the largest credible exit in the sector, the verdict cannot be FUND without a written override.
- When the investor contributes work instead of cash, value the forgone fees as the cheque (see `negotiation-cofounder-equity`).

## Output template

```
SCREEN: <company>, <round>, <date>
Verdict: FUND / TRACK (<milestone, date>) / PASS
One-line reason
Evidence ledger (top 10 facts, tagged)
Criteria fit table
Red flags: | Flag | Evidence | Severity | Test to clear |
Fund maths: entry %, exit %, exit value to return fund, plausibility
Pre-mortem (3 lines)
What we would need to believe (3 testable statements)
Next step and owner; courteous message to founder if PASS (draft)
```

See [examples/deal-screen-worked-example.md](examples/deal-screen-worked-example.md).

## References

- Hustle Fund memo template for evidence tags: https://www.hustlefund.vc/post/investment-memo-template
- Red-flag catalogue in this skill's references, written from first principles.
