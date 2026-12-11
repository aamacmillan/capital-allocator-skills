---
name: cio-risk-budget
description: "Decompose ex-ante portfolio risk by sleeve, compare it with a risk budget, compute tracking error, solve weights that match a budget (risk parity or custom budgets) and run stress scenarios, using a deterministic script. Use when setting risk limits, checking whether an allocation fits the policy, explaining where risk comes from, or reacting to a drawdown."
---

# Risk budget

Capital weights hide where risk sits. A 50% equity weight can carry 65% to 90% of portfolio volatility. This skill makes the risk allocation explicit, compares it with what the policy intends, and tests it under stress.

Not financial, investment, tax or legal advice. Ex-ante risk numbers are model outputs with known limits.

## Inputs

- Weights by sleeve (from `cio-asset-allocation`), volatilities and a correlation matrix with source and date. For private assets, unsmooth reported returns or use a listed proxy; reported private volatility understates economic risk.
- The risk budget from the IPS: target share of total risk per sleeve, total volatility range, or tracking error versus a reference portfolio.
- Stress scenarios: at least one historical-style equity drawdown, one inflation or rates shock, and one liquidity scenario.

## Formulas (implemented in `scripts/risk_budget.py`)

- Covariance: Sigma = D C D, with D the diagonal of volatilities and C the correlation matrix.
- Portfolio volatility: sigma_p = sqrt(w' Sigma w).
- Marginal contribution: MCR_i = (Sigma w)_i / sigma_p. Risk contribution: RC_i = w_i x MCR_i. Contributions sum to sigma_p.
- Tracking error: sqrt(a' Sigma a) with active weights a = w - b.
- Budget-matched weights: solve RC_i / sigma_p = b_i by cyclical coordinate descent (Griveau-Billion, Richard and Roncalli, 2013). Equal budgets give equal risk contribution (risk parity).

## Workflow

1. Build the input JSON; check that the correlation matrix is symmetric with ones on the diagonal (the script refuses otherwise).
2. Run the script. Read share of risk next to weight for every sleeve.
3. Mark breaches where the share of risk differs from budget by more than the tolerance (default 5 points).
4. For each breach, state the cheapest fix: a weight change, a different implementation (lower-beta manager, hedged version), or a budget change approved by the committee.
5. Read the stress table. If any loss exceeds the IPS drawdown tolerance, escalate even if volatility is within range.
6. Hand the findings to `cio-asset-allocation` (weight changes) or `cio-ic-process` (budget changes, breaches).

- Exit codes: 0 = no warnings; 1 = report with warnings (see Checks); 2 = input error (one line on stderr).

## Decision rules

- A sleeve whose share of risk is more than 1.5 times its capital weight needs an explicit reason in the IPS (for example, equity in a growth-oriented pool).
- Volatility within range but stress loss beyond tolerance: the stress result governs.
- Do not lever a risk-parity solution to hit a return target unless leverage is permitted in the IPS and its financing and margin risks are modelled separately.
- Use correlations from stressed periods for the stress view; normal-period correlations understate joint losses.

## Checklist

- [ ] Inputs sourced and dated; private-asset volatility unsmoothed or proxied
- [ ] Risk contributions sum to portfolio volatility (script check line)
- [ ] Breaches listed with proposed fixes
- [ ] Tracking error vs the reference portfolio reported
- [ ] At least three stress scenarios, losses compared with tolerance
- [ ] Limits of the model stated (normal, linear, single period)

## Output template

```
RISK BUDGET REPORT (<date>)
Portfolio volatility: X% (range in IPS: a% to b%)
Table: weight, share of risk, budget, gap, breach
Tracking error vs reference portfolio: Y%
Stress losses vs tolerance
Breaches and recommended fixes
Model limits
```

See [examples/risk-budget-worked-example.md](examples/risk-budget-worked-example.md).

## References

- Griveau-Billion, Richard and Roncalli, "A Fast Algorithm for Computing High-dimensional Risk Parity Portfolios" (2013), SSRN 2325255: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2325255
- Euler allocation of risk for homogeneous risk measures is standard; see Roncalli, "Introduction to Risk Parity and Budgeting" (2013).
