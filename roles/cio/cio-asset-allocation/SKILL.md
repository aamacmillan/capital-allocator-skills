---
name: cio-asset-allocation
description: "Set or review strategic and tactical asset allocation, policy ranges and rebalancing for a multi-asset portfolio, including private-asset pacing and the denominator effect, with a deterministic rebalancing script that respects bands and illiquid holdings. Use when deciding weights, checking drift, sizing a rebalance, or planning commitments to private funds."
---

# Asset allocation and rebalancing

Allocation explains most of the variation in a diversified portfolio's returns over time, so it deserves most of the committee's attention. This skill builds the policy weights, the ranges around them and the rules for getting back inside the ranges.

Not financial, investment, tax or legal advice. Outputs are drafts for the investment committee.

## Inputs

- The IPS (return objective, risk tolerance, liquidity floor, constraints). If missing, stop and run `cio-investment-policy`.
- Capital market assumptions for each asset class: expected return, volatility, correlations, with source and date. Label house views as assumptions.
- Current holdings at market value, with liquidity terms for each line.
- Private-asset commitments, unfunded amounts, expected calls and distributions.

## Workflow

1. **Building blocks.** Group holdings by economic role (growth, defensive, real assets and inflation, diversifiers, liquidity). Classify by risk exposure; the legal wrapper does not decide the bucket.
2. **Candidate portfolios.** Build three to five candidates spanning the IPS risk range. For each, compute expected return, volatility and stress losses with `cio-risk-budget`. Prefer simple, explainable mixes over optimiser output that swings on small input changes.
3. **Select and set ranges.** Choose the candidate that meets the return requirement at the lowest risk that fits the tolerance. Set ranges per sleeve: wider for volatile or illiquid sleeves, narrower for liquid core sleeves. A common start is plus or minus 20% to 25% of the target weight for liquid sleeves (a 40% target gets about plus or minus 5 points).
4. **Rebalancing rule.** Choose calendar, band, or both. Document whether breaches go back to target or to the band edge, who executes, and whether cash flows are used first.
5. **Run the rebalance.** Use `scripts/rebalance.py`. Illiquid holdings are held fixed; the script reports residual drift caused by them instead of hiding it.
6. **Private-asset pacing.** Commit enough each year to reach and hold the target net asset value, given call and distribution rates. Check the liquidity floor under a stress where calls speed up and distributions stop for two years.
7. **Tactical tilts (optional).** Only within ranges, sized by the risk budget, with a written thesis, a time limit and an exit trigger.

## Decision rules

- Rebalance with cash flows first, then trades. Do not trade to fix drift inside the band.
- Illiquid sleeve above its range because public markets fell (the denominator effect): slow new commitments, do not sell at secondary discounts unless the liquidity floor is at risk.
- A tactical tilt without a written exit trigger is not approved.
- Any allocation whose stress loss exceeds the IPS drawdown tolerance goes back to the committee.

## Checklist

- [ ] Capital market assumptions sourced and dated
- [ ] Candidates compared on return, volatility, stress loss and liquidity
- [ ] Chosen allocation meets the required return or the gap is stated
- [ ] Ranges set per sleeve, with reasoning
- [ ] Rebalancing rule documented (trigger, target or edge, cash-flow use, execution)
- [ ] Private pacing plan with stress-case liquidity
- [ ] `rebalance.py` output attached for the current position

## Output template

```
ALLOCATION RECOMMENDATION (<date>)
Policy portfolio: | Sleeve | Target | Range | Role | Benchmark |
Expected return (geometric) and volatility, with sources
Stress losses (from cio-risk-budget)
Current vs policy, and trades (rebalance.py output)
Private pacing: commitments by year, liquidity coverage in stress
Decisions requested
```

See [examples/allocation-worked-example.md](examples/allocation-worked-example.md) and the input file `examples/rebalance-input.json`.

## Script

`python3 scripts/rebalance.py examples/rebalance-input.json [--json]`. Input format and rules are in the script header. Exit code 1 when an asset stays outside its band or a negative position would result.

- Exit codes: 1 when an asset stays outside its band or a negative position would result; 2 for input errors (one-line message on stderr).

## References

- Brinson, Hood and Beebower, "Determinants of Portfolio Performance", Financial Analysts Journal (1986), and the follow-up discussion in Ibbotson and Kaplan, "Does Asset Allocation Policy Explain 40, 90, or 100 Percent of Performance?", Financial Analysts Journal (2000). Read both before quoting a percentage.
