# Worked example: where the risk sits in a fictional endowment

Fictional example. Weights, volatilities, correlations and scenarios are illustrative assumptions.

Input: `examples/risk-budget-input.json`. Run: `python3 scripts/risk_budget.py examples/risk-budget-input.json`.

```
Portfolio volatility (ex ante, annualised): 12.09%
| Asset | Weight | Vol | Marginal contribution | Risk contribution | Share of risk | Budget | Gap |
| Global equity | 50.0% | 16.0% | 15.56% | 7.78% | 64.4% | 55.0% | +9.4% BREACH |
| Private equity and VC | 15.0% | 25.0% | 21.99% | 3.30% | 27.3% | 25.0% | +2.3% |
| Investment grade bonds | 25.0% | 6.0% | 1.26% | 0.32% | 2.6% | 10.0% | -7.4% BREACH |
| Real assets | 10.0% | 12.0% | 6.95% | 0.70% | 5.8% | 10.0% | -4.2% |
Tracking error vs benchmark: 3.29%
Weights that match the risk budget: equity 34.13%, PE and VC 11.13%, bonds 42.42%, real assets 12.32% (volatility 9.28%)
Stress: equity drawdown with rates down -20.5%; inflation shock -13.0%
```

## Reading it

- Equity and private equity together hold 65% of capital and about 92% of risk. The budget intended 80%.
- Bonds carry 2.6% of risk against a 10% budget. Their main job here is the equity-drawdown scenario, where they add +1.25 points.
- The inflation shock hurts bonds and equities together (-13.0%). The budget has no sleeve that clearly protects against it beyond real assets at 10%.

## Recommendation (draft)

1. Do not move to the budget-matched weights in one step. Their volatility (9.28%) falls below the IPS range of 10% to 12% and the expected return would fall short of the requirement.
2. Ask the committee to choose: raise the equity budget to 62% (matching the current allocation, honest about where risk sits), or move 5 points from equity to bonds and real assets and accept a lower expected return. Prepare both in `cio-ic-process`.
3. Add an inflation-linked bond sleeve to the candidate set for the next allocation review.
