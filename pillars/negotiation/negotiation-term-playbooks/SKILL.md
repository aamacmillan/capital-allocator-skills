---
name: negotiation-term-playbooks
description: "Term-by-term negotiation playbooks for venture and growth deals from both sides: valuation and pool, liquidation preference, anti-dilution, board, protective provisions, pro rata, drag-along, founder vesting and acceleration, information rights, no-shop, SAFE caps and discounts, side letters, adviser fees. Each playbook gives the interest behind the term, the opening ask, fallbacks, what to trade and the language to use. Use during a live negotiation or when drafting a markup position."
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

### Adviser fees: retainer, success fee, tail, non-circumvention
- Their interest (adviser): predictable income during the raise and a fee on capital they sourced. Their interest (company): pay only for capital that actually closes, and only to the adviser who caused it.
- Retainer: Founder ask: small monthly retainer for a fixed term of 3 to 6 months, fully credited against the success fee. Fallback: retainer credited at 50% to 100% against the success fee. Adviser ask: retainer for the engagement period, credited against the success fee. Fallback: retainer not credited but reduced in size.
- Success fee base: Founder ask: introduced capital only, meaning capital from investors the adviser introduced in a documented written introduction. Fallback: introduced capital plus a lower rate on other capital in the round. Adviser ask: all capital raised in the round during the engagement. Fallback: introduced capital only.
- Percentage and tiers: Founder ask: a single flat percentage on introduced capital, with a cap on the total fee. Fallback: tiers that step down as the amount raised goes up. Adviser ask: tiers that step up at higher amounts, with a minimum fee per closing. Fallback: flat percentage with a minimum fee.
- Minimum and cap: Founder ask: no minimum, hard cap stated as a cash amount. Fallback: minimum that applies only if the round closes above an agreed amount. Adviser ask: minimum fee per introduced investor. Fallback: minimum only on the first closing.
- What counts as a closing: Founder ask: cash received in the company bank account, fee payable within 30 days of receipt. Fallback: fee payable on signed documents with a clawback if funds do not arrive. Adviser ask: fee due on signing of definitive documents. Fallback: fee due on receipt of funds.
- Tail: Founder ask: 6 months, limited to a named list of investors introduced during the engagement, fee due only if the investment closes within the tail. Fallback: 12 months, named list, closing within the tail. Adviser ask: 12 to 24 months, any investor first introduced during the engagement, fee due if documents are signed within the tail even if closing is later. Fallback: signed within the tail for named investors only.
- Non-circumvention and exclusivity: Founder ask: non-circumvention limited to the named list and the tail period; no exclusivity. Fallback: exclusivity for a short fixed period with a break right if the adviser misses agreed milestones. Adviser ask: non-circumvention for any introduced investor plus exclusivity for the engagement. Fallback: exclusivity dropped, non-circumvention kept for the tail.
- Termination and notice: Founder ask: either side on 2 weeks written notice, tail applies only to introductions made before the notice date. Fallback: 30 days notice. Adviser ask: company may terminate only for cause, or on 60 days notice with the tail preserved. Fallback: 30 days notice with the tail preserved.
- Expenses: Founder ask: no expenses, or a monthly cap with prior written approval above it. Fallback: a single capped amount for the whole engagement, receipts required. Adviser ask: reasonable expenses reimbursed. Fallback: capped expenses.
- Definition of "introduced investor": an investor named in a written introduction (email or letter) from the adviser to the company during the engagement, with the date of the first meeting recorded. Investors already in the company pipeline before the engagement date are excluded; keep a shared list, agreed weekly, of who is introduced and when.
- Licensing: check that the person receiving a success fee for investor introductions is licensed or otherwise permitted to arrange introductions in the relevant jurisdiction (see `gulf-regulatory-routes`, tagged verify).
- Trade: a longer tail or a higher percentage in exchange for a shorter exclusivity, or a lower retainer in exchange for a higher success fee.

## Output template

```
MARKUP POSITION: <deal>, <date>
| Term | Their draft | Our ask | Fallback | Trade | Owner |
Notes for counsel
```

See [examples/playbook-worked-example.md](examples/playbook-worked-example.md).
