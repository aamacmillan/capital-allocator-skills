---
name: negotiation-term-playbooks
description: "Term-by-term negotiation playbooks for venture and growth deals from both sides: valuation and pool, liquidation preference, anti-dilution, board, protective provisions, pro rata, drag-along, founder vesting and acceleration, information rights, no-shop, SAFE caps and discounts, side letters. Each playbook gives the interest behind the term, the opening ask, fallbacks, what to trade and the language to use. Use during a live negotiation or when drafting a markup position."
---

# Term-by-term playbooks

Each playbook explains why the other side wants the term, what to ask for, where to fall back, and what to trade for it. Use with `vc-term-sheet-review` (what the clause says and how it compares with the norm) and `negotiation-concession-strategy` (when to move).

Not legal, tax or investment advice. Counsel drafts the final language.

## How to read a playbook

- **Their interest**: why they ask. Address the interest and the position often moves.
- **Founder ask / fallback** and **Investor ask / fallback**: opening and realistic second position.
- **Trade**: what is usually given in exchange.

## Playbooks

### Valuation and option pool
- Their interest (investor): ownership target for the fund model; enough pool so the next round does not dilute them.
- Founder ask: pool sized to a written 18 to 24 month hiring plan; quote effective pre-money. Fallback: accept a larger pool with the excess created post-money or with a true-up that returns unused shares.
- Investor ask: pool in the pre-money sized to the plan plus a buffer. Fallback: a smaller pool with a commitment to top up before the next round.
- Trade: higher headline valuation against a larger pre-money pool rarely helps founders; compare effective pre-money with `offer_compare.py`.

### Liquidation preference
- Their interest: downside protection in modest exits.
- Founder ask: 1x non-participating. Fallback: participation capped at 2x to 3x total return.
- Investor ask: 1x non-participating at seed and Series A in normal markets; participation or multiples only with a clear risk reason. Fallback: senior 1x instead of participation.
- Trade: a lower valuation for clean preferences is often better for founders below the median exit; prove it with the proceeds table.

### Anti-dilution
- Their interest: protection against a down round.
- Founder ask: broad-based weighted average, with carve-outs for the option pool and strategic issues. Fallback: same, with pay-to-play attached so non-participating investors lose protection.
- Investor ask: broad-based weighted average. Full ratchet only in rescue situations.

### Board
- Their interest: oversight and information.
- Founder ask: founder majority at seed; at Series A, 2 founders, 1 investor, or 2-1-1 with an independent agreed by both. Fallback: observer seat instead of a director seat.
- Investor ask: one seat for the lead. Fallback: observer plus enhanced information rights.

### Protective provisions
- Their interest: no changes that harm their security without consent.
- Founder ask: limit to series-level matters (charter changes adverse to the series, senior securities, sale, liquidation, dividends, redemptions, board size). Fallback: debt threshold set at a meaningful amount; no operating vetoes.
- Investor ask: the standard list plus material debt. Fallback: drop budget and hiring approvals.

### Pro rata and super pro rata
- Founder ask: pro rata only for major investors above a threshold; no super pro rata. Fallback: super pro rata for the lead for one round only.
- Investor ask: pro rata for major investors. Fallback: pro rata on a best-efforts basis if the next lead needs room.

### Drag-along
- Founder ask: requires board, majority of preferred and majority of common; minimum price or return threshold; founders not required to give non-competes or uncapped indemnities. Fallback: majority of preferred plus board.

### Founder vesting and acceleration
- Founder ask: credit for time already served (months worked before the round count as vested); double-trigger acceleration of 50% to 100% of unvested shares. Fallback: partial credit, double trigger at 50%.
- Investor ask: four-year vesting from closing with a one-year cliff. Fallback: credit for time served.
- Leaver terms in UK, ADGM and DIFC style documents: see `negotiation-cofounder-equity`.

### Information rights
- Founder ask: annual and quarterly accounts for major investors. Fallback: monthly management accounts to the lead only.

### No-shop and exclusivity
- Founder ask: 30 days, ending automatically if the investor withdraws or changes terms. Fallback: 45 days.

### SAFE terms (cap, discount, MFN, pro rata side letter)
- Founder ask: post-money cap with no discount, or discount with no cap at very early stage; MFN only until the next SAFE. Fallback: cap plus 10% to 20% discount.
- Investor ask: cap and discount; pro rata side letter. Fallback: cap only.
- Remember: post-money SAFEs fix the investor's percentage and put the dilution from later SAFEs on the founders. See `negotiation-safe-and-priced-rounds`.

### Side letters
- Disclose side letters to the lead; avoid rights that conflict with the main documents (information, MFN, pro rata).

## Output template

```
MARKUP POSITION: <deal>, <date>
| Term | Their draft | Our ask | Fallback | Trade | Owner |
Notes for counsel
```

See [examples/playbook-worked-example.md](examples/playbook-worked-example.md).
