---
name: cio-investment-policy
description: "Draft or review an investment policy statement (IPS) for an endowment, foundation, family office or treasury: objectives, required return, risk tolerance, liquidity, time horizon, constraints, governance, rebalancing and review cycle, with a deterministic required-return and liquidity-coverage script. Use when an IPS is missing, stale or disputed, or before any allocation decision."
---

# Investment policy statement

The IPS is the contract between the owners of capital and the people who manage it. It says what the money is for, how much risk is acceptable, who decides what, and how success is measured. Every later decision is checked against it.

Not financial, investment, tax or legal advice. The IPS is adopted by the governing body with its advisers.

## Inputs to collect

- Purpose of the capital and its liabilities: spending policy, grant commitments, distributions to family members, operating reserves, capital calls owed.
- Size today, expected inflows and outflows for five years.
- Time horizon and whether the pool is perpetual.
- Risk capacity (how much loss the organisation can absorb without missing obligations) and risk willingness (what the board will tolerate without forcing a sale at the bottom). Use the lower of the two.
- Liquidity needs: outflows, unfunded commitments to private funds, collateral, emergencies.
- Legal, regulatory, tax, religious or values constraints; currency of liabilities.
- Governance: who approves the IPS, the allocation, managers, and exceptions; delegated authority limits.

## Workflow

1. **Return requirement.** Run `scripts/required_return.py` with spending rate, inflation and all-in costs. Use the geometric figure; the additive shortcut understates it. If the portfolio's expected volatility is known, report the arithmetic return needed too.
2. **Risk tolerance.** Express it three ways the board can understand: maximum peak-to-trough drawdown it would hold through, probability of a real loss over the horizon it accepts, and the risk budget (portfolio volatility or tracking error vs a reference portfolio).
3. **Liquidity.** Run the liquidity block of the script: liquid-within-30-days assets after a stress haircut against 24 months of outflows plus unfunded commitments. Policy floor: coverage of at least 1.0x in the stress case; most boards set 1.5x.
4. **Constraints and exclusions.** List them, with the source document for each.
5. **Strategic asset allocation reference.** State the policy portfolio or a simple reference portfolio (for example a listed equity and bond mix) against which value added is measured. Detailed weights live in `cio-asset-allocation`.
6. **Governance.** Decision rights matrix (board, investment committee, CIO, consultant, custodian), conflicts policy, delegated limits, escalation for breaches.
7. **Monitoring and review.** Reporting frequency, benchmarks per sleeve, rebalancing policy reference, annual IPS review, triggers for an off-cycle review.

- Exit codes: 0 = no warnings; 1 = report with warnings (liquidity coverage below 1.0x); 2 = input error (one line on stderr).

## Decision rules

- If the required geometric return exceeds the expected return of any portfolio that fits the risk tolerance, say so plainly. The options are: lower spending, accept more risk, or accept erosion of real value. Do not hide the gap in optimistic assumptions.
- If risk capacity and risk willingness diverge, the IPS uses the lower one and records the difference.
- Liquidity coverage below 1.0x in the stress case blocks any new illiquid commitment until fixed.
- Any constraint without a cited source is marked as an assumption to confirm.

## IPS checklist

- [ ] Purpose and beneficiaries stated in one paragraph
- [ ] Return objective as a real and nominal geometric figure, with the calculation
- [ ] Risk tolerance in drawdown, loss probability and volatility or tracking-error terms
- [ ] Time horizon and liquidity requirement with coverage ratio
- [ ] Constraints: legal, tax, regulatory, currency, values, concentration
- [ ] Policy portfolio or reference portfolio, with ranges
- [ ] Rebalancing policy (bands, frequency, who executes)
- [ ] Decision rights matrix and conflicts policy
- [ ] Benchmarks for the total portfolio and each sleeve
- [ ] Reporting cadence and annual review date
- [ ] Breach and exception procedure

## Output template

```
INVESTMENT POLICY STATEMENT (DRAFT v<n>, <date>)
1. Purpose and beneficiaries
2. Return objective: required geometric nominal return X% = (1+spending)(1+inflation)(1+costs)-1; real objective Y%
3. Risk tolerance: max drawdown tolerated Z%; probability of real loss over N years; risk budget
4. Liquidity: coverage ratio C.Cx (stress); minimum floor
5. Time horizon
6. Constraints and exclusions (source for each)
7. Policy portfolio and ranges
8. Rebalancing policy
9. Governance and decision rights
10. Benchmarks and reporting
11. Review cycle and triggers
Appendix: calculations (script output), assumptions list, open questions
```

See [examples/ips-worked-example.md](examples/ips-worked-example.md).

## References

- CFA Institute, "Elements of an Investment Policy Statement for Institutional Investors" (2010): https://www.cfainstitute.org/
- Volatility drag approximation (arithmetic mean is roughly the geometric mean plus half the variance) is standard portfolio arithmetic; treat it as an approximation for moderate volatilities.
