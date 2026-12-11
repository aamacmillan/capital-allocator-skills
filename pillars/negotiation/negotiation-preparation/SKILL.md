---
name: negotiation-preparation
description: "Prepare for an investment negotiation: interests behind positions, BATNA for each side, walk-away and target, a zone-of-possible-agreement test, comparison of competing offers on effective pre-money and proceeds to common at several exits, a weighted scorecard, and a one-page negotiation plan, using a deterministic script. Use before a term sheet discussion, when choosing between offers, or when a negotiation feels stuck."
---

# Negotiation preparation

Preparation sets the range in which a deal can happen and makes it clear when to walk away. It also prevents the most common mistake in competing offers: choosing the higher headline valuation with worse economics.

Not legal, tax or investment advice.

## Inputs

- The other side's proposal and any competing proposals.
- Cap table (common shares, unissued pool) and exit scenarios.
- What each side needs: timing, ownership, control, signalling, fund economics.

## Workflow

1. **Interests.** For each side, list what they need and why (for example, the lead needs 15% ownership for its fund model; the founder needs to keep board control until the next round). Positions are what they ask for; interests explain why.
2. **BATNA.** Best alternative if this deal fails, for each side, with evidence: other term sheets, runway, a bridge, a smaller round. Estimate theirs; be honest about yours.
3. **Walk-away and target.** For each important issue write the walk-away (worst acceptable) and the target (best realistic). Valuation, preference, pool, board are the usual ones.
4. **ZOPA test.** For single numeric issues, the script checks whether your walk-away and their estimated walk-away overlap. No overlap means: move to other issues, improve your BATNA, or walk.
5. **Compare offers.** Run `scripts/offer_compare.py` with each offer. Compare effective pre-money and proceeds to common at bear, base and bull exits; the headline valuation alone misleads.
6. **Scorecard.** Weight the issues (economics, control, speed and certainty, partner fit) and score each package 0 to 10. The script ranks packages.
7. **Plan.** Write the one-page plan below.

## Decision rules

- `scripts/offer_compare.py` exits 1 when the report has warnings, 0 otherwise, and 2 for input errors (one line on stderr).

- A higher headline with a larger pre-money pool or participation can pay common holders less at modest exits. Decide on the proceeds table.
- If your BATNA is weak (under six months of runway, no other offer), say so in the plan and prioritise certainty and speed over price.
- Never reveal the walk-away. Do share interests when that helps the other side find a package that works.
- If the ZOPA is empty on valuation, look for structure: a smaller round now, milestones, a SAFE with a cap and discount, or a different lead.

## One-page plan

```
NEGOTIATION PLAN: <deal>, <date>
Our interests / their interests
BATNA: ours (evidence) / theirs (estimate, evidence)
Issues: | Issue | Walk-away | Target | Opening | Priority |
ZOPA results (script)
Offer comparison: effective pre-money, proceeds to common at 3 exits (script)
Scorecard ranking
Opening move, first concession available, trades we want
Who speaks, who decides, deadline
```

See [examples/preparation-worked-example.md](examples/preparation-worked-example.md).

## References

- Fisher, Ury and Patton, "Getting to Yes" (BATNA, interests and positions).
- Raiffa, "The Art and Science of Negotiation" (ZOPA, reservation values).
