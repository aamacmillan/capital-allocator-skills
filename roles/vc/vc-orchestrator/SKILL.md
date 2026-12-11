---
name: vc-orchestrator
description: "Entry point for venture capital investing work: routes between sourcing, deal screening with an evidence ledger, due diligence, term sheet review, cap table and dilution modelling, board work and follow-on decisions, and hands decisions to the IC process. Use when someone asks for help with a startup investment, a deal pipeline, a term sheet, a portfolio company or a follow-on, and the right sub-skill is not yet clear."
---

# VC orchestrator

Routes venture work through the life of an investment: find, screen, diligence, price and paper, support, and decide on follow-ons. Each step hands the next a short, evidence-tagged summary so nothing is re-asked and no claim turns into a fact by repetition.

Not financial, investment, tax or legal advice. Outputs are drafts for the investment team and its counsel.

## Sub-skills

| Stage | Skill | Main output |
|---|---|---|
| Find | `vc-sourcing` | Thesis map, sourcing channels, weekly pipeline review |
| Screen | `vc-deal-screen` | Evidence ledger, red-flag hunt, FUND / TRACK / PASS screen memo |
| Diligence | `vc-due-diligence` | Request list, legal and commercial findings, ranked red-flag register |
| Price and paper | `vc-term-sheet-review` | Clause-by-clause review, negotiation priorities |
| Model | `vc-cap-table-dilution` | Ownership by round, SAFE and note conversion, exit waterfall (script) |
| Support | `vc-board-work` | Board pack review, KPI dashboard, board minutes and resolutions checklist |
| Reinvest | `vc-follow-on-decisions` | Pro rata maths, expected value of follow-on dollars, reserve plan (script) |

Shared and cross-role skills: `cio-ic-process` (IC memo and decision record), `negotiation-orchestrator` (preparation and concessions once terms are live), `gulf-regulatory-routes` (UAE licences and free zones), `pipeline-financial-model-check` (sanity check a company's model).

## Routing rules

1. A new company or deck arrives: `vc-deal-screen`. Do not start diligence before a screen says TRACK or FUND.
2. Screen passes: `vc-due-diligence`, scoped by the screen's open questions. Run `vc-cap-table-dilution` as soon as a cap table arrives.
3. A term sheet is drafted or received: `vc-term-sheet-review`, then `negotiation-orchestrator` for the live negotiation.
4. Decision needed: `cio-ic-process` with the screen, diligence register, term review and cap table output attached.
5. After close: `vc-board-work` for each board cycle.
6. A portfolio company raises again: `vc-follow-on-decisions`, with fresh `vc-due-diligence` scoped to what changed.

## Evidence ledger (used by every sub-skill)

Tag every material statement: `[verified | founder claim | our assumption] · source · as-of date`. A number with no source is an assumption. Missing data is a finding: write "not provided", never estimate silently.

## Handoff block

```
HANDOFF  From: <skill>  To: <skill>  Date: <YYYY-MM-DD>
Company / round / our role (lead, co-lead, follow)
Verdict so far and the reason
Evidence ledger extract (top 10 facts with tags)
Checklist: every derived number is tagged [recomputed], [claim: not recomputed] or [mismatch]
Red flags open (severity, owner, test)
Numbers produced (script, input file)
Decision needed, by whom, by when
```

## Standing rules

- The deal is a PASS until the evidence says otherwise. Be blunt about the deal and respectful about the people.
- One recommendation. If two options are close, choose and say why.
- Separate what the team can verify itself from what needs counsel, an accountant or a regulator.
- Prepare documents and messages as drafts. Never sign, send, wire or accept terms.
