# Worked example: rebalancing a fictional family office portfolio after a withdrawal

Fictional example. The family office and all numbers are invented.

## Situation

The Harrow Family Office (fictional) holds USD 110m. Policy: global equity 50% (band 5 points), investment grade bonds 25% (band 4), private equity and VC 15% (band 5, illiquid), real assets 10% (band 3). The family needs USD 4m in cash this quarter.

## Run

`python3 scripts/rebalance.py examples/rebalance-input.json`

```
| Asset | Target | Band | Weight now | Status | Trade | Weight after |
|---|---|---|---|---|---|---|
| Global equity | 50.0% | +/-5.0% | 55.5% | BREACH | USD -8,000,000 | 50.0% |
| Investment grade bonds | 25.0% | +/-4.0% | 20.0% | BREACH | USD +4,500,000 | 25.0% |
| Private equity and VC | 15.0% | +/-5.0% | 17.3% | ok (illiquid, held) | USD +0 | 17.9% |
| Real assets | 10.0% | +/-3.0% | 7.3% | ok | USD -500,000 | 7.1% |
One-way turnover: 6.1% of assets.
```

## Reading it

- Equity sale of USD 8m funds the USD 4m withdrawal and USD 4.5m of bond purchases. Real assets give up USD 0.5m because they absorb the balance pro rata.
- Private equity rises to 17.9% of the smaller total: the denominator effect. Still inside its band, so no action, but new commitments for next year should be cut. Real assets at 7.1% sit 0.1 points inside the lower edge.

## Recommendation (draft for the committee)

1. Approve the trades above, executed over five trading days.
2. Override the pro rata rule for real assets: fund the USD 0.5m from equity instead, leaving real assets at 7.5%. The script was rerun with real assets marked as fixed for this decision; the alternative output is attached to the pack.
3. Reduce 2027 private commitments from USD 8m to USD 5m until private equity is back below 16%.

## What would change this

- A tax cost on the equity sale above 0.5% of the amount sold: use the band edge (`"rebalance_to": "edge"`) instead of target, which cuts the equity sale.
