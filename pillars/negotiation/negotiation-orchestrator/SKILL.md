---
name: negotiation-orchestrator
description: "Entry point for negotiating investment terms from either side (founder, investor, operator taking equity, LP or GP): routes between preparation (BATNA, ZOPA, walk-away, offer comparison script), term-by-term playbooks, concession strategy, SAFE and priced-round mechanics, co-founder equity and fees-for-equity, and closing and post-close checklists. Use when terms are on the table or about to be, and the user needs a plan, a position or a checklist."
---

# Negotiation orchestrator

Investment negotiations are repeated games with people you will work with for years. The aim is terms you can live with at the worst plausible outcome, reached without spending more goodwill than the terms are worth. Preparation decides most of the result.

Not legal, tax or investment advice. Every agreed point stays a draft for the principal and their counsel. The agent never accepts, signs or confirms terms.

## Sub-skills

| Need | Skill | Output |
|---|---|---|
| Prepare | `negotiation-preparation` | BATNA, walk-away, target, ZOPA test, offer comparison (script), priorities |
| Know the terms | `negotiation-term-playbooks` | Clause playbooks with asks, fallbacks and trades |
| Run the exchange | `negotiation-concession-strategy` | Concession plan, sequencing, scripts for hard moments |
| Instruments | `negotiation-safe-and-priced-rounds` | Plain explanation of SAFEs, notes, priced rounds, with maths |
| Operator equity | `negotiation-cofounder-equity` | Co-founder splits, fees-for-equity, vesting and leaver terms (script) |
| Finish | `negotiation-closing-and-post-close` | Closing checklist, conditions, post-close obligations |

Related: `vc-term-sheet-review` (clause review), `vc-cap-table-dilution` (ownership and waterfall), `gulf-regulatory-routes` (UAE structures, licences, free zones).

## Routing rules

1. Term sheet received or expected: `vc-term-sheet-review` for the clause table, then `negotiation-preparation`.
2. Instrument not yet chosen, or someone needs the mechanics explained: `negotiation-safe-and-priced-rounds`.
3. Equity for work, a late co-founder, or an adviser grant: `negotiation-cofounder-equity`, then `negotiation-preparation`.
4. Live exchange of positions: `negotiation-concession-strategy` with the playbooks open.
5. Terms agreed in principle: `negotiation-closing-and-post-close`.

## Standing rules

- Write the walk-away before the first conversation, with numbers.
- Convert every term into money (proceeds at three exits) or control (who decides what). Use the scripts.
- Trade; do not give. Every concession buys something specific.
- Keep a written log of positions exchanged, with dates.
- Separate the relationship from the terms: be firm on the terms and generous with the people.
