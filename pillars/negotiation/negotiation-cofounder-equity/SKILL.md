---
name: negotiation-cofounder-equity
description: "Split and negotiate founder and co-founder equity, including late-joining co-founders and fees-for-equity arrangements (reduced cash fees in exchange for shares or a convertible instrument): vesting and cliffs, acceleration, good and bad leaver terms, IP carve-outs, and a deterministic script that values forgone fees, applies a risk premium, models dilution, builds a vesting schedule and computes leaver outcomes. Use when agreeing a founder split, joining a company as a co-founder or operator for equity, or reviewing a shareholders' agreement's founder terms."
---

# Co-founder equity and fees-for-equity

Equity agreed on a handshake becomes a dispute when someone leaves. Fix the split, the vesting and the leaver terms in writing before the work starts, and price any fee reduction explicitly.

Not legal, tax or investment advice. Tax on shares received for services differs by jurisdiction and can arise at grant; take tax advice before signing.

## Workflow

1. **Contributions.** List each person's contributions: time (full or part), cash, IP, network, prior work, forgone salary or fees. Value unpaid time at a fair market rate. Dynamic split frameworks such as Slicing Pie (https://slicingpie.com/) give a reference point for unpaid contributions.
2. **Structure.** Choose among co-founder shares with reverse vesting, a convertible instrument for the fee gap, advisory options, or a hybrid with a success fee. See section 6 of the reference.
3. **Price the trade** with `scripts/fees_for_equity.py`: forgone fees, cash-equivalent percentage, premium, dilution, vesting and leaver outcomes.
4. **Terms.** Vesting, cliff, acceleration, leaver definitions, IP carve-outs, restrictive covenants, decision rights. Reference: [references/founder-equity-and-leaver-terms.md](references/founder-equity-and-leaver-terms.md).
5. **Walk-away.** Minimum months, minimum cash, minimum equity after modelled dilution, and leaver terms you will not accept. Feed into `negotiation-preparation`.
6. **Draft** the term summary for counsel. The agent never accepts or signs.

## Formulas

- Forgone fees F = (standard monthly fee - cash monthly fee) x months
- Cash-equivalent stake = F / post-money valuation
- Premium stake = cash-equivalent stake x risk premium multiple (state why the multiple is justified)
- Expected stake at exit = premium stake x share retained through later rounds (for example 0.65 if later rounds dilute by 35% in total)
- Vesting at month m (cliff c, total T months): 0 if m < c; otherwise shares x min(m, T) / T
- Leaver value = kept shares x fair market value + bought-back shares x buyback price

## Script

```
python scripts/fees_for_equity.py examples/fees-for-equity-input.json
python scripts/fees_for_equity.py examples/fees-for-equity-input.json --json
```

Exit codes: 1 when the report has warnings, 0 otherwise; 2 for input errors (one-line message on stderr).

Input keys: `fees`, `valuation.post_money`, `risk_premium_multiple`, `dilution_retained`, optional `convertible_accrual.cap_post_money`, `vesting` (total_shares, months, cliff_months, as_of_month), `leaver` (type good or bad, fmv_per_share, cost_per_share, treatment of vested and unvested shares).

## Checklist

- [ ] Contributions listed and valued
- [ ] Structure chosen with reasons
- [ ] Script run; headline percentage tested against the premium and dilution
- [ ] Vesting starts on the agreement date; credit for time served agreed
- [ ] Bad-leaver definition limited to fraud, serious breach or proven cause; vested shares protected
- [ ] Fair market value set by an independent valuer
- [ ] Prior IP and other clients' work carved out
- [ ] Success-fee base, tail and timing defined if a hybrid
- [ ] Tax advice taken in each relevant jurisdiction

## Output template

```
CO-FOUNDER TERMS SUMMARY (draft for counsel)
Parties, role, time commitment
Structure: <shares / convertible / options / hybrid>
Economics: forgone fees, cash-equivalent %, agreed %, expected % after dilution
Vesting: schedule, cliff, start date, credit
Acceleration: trigger, %
Leaver terms: good, bad, price, valuer
IP, covenants, decision rights
Walk-away and open points
```

See [examples/cofounder-worked-example.md](examples/cofounder-worked-example.md).
