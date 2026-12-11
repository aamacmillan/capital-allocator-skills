---
name: cio-orchestrator
description: "Entry point for chief investment officer work on a multi-asset portfolio: routes to investment policy, asset allocation, risk budgeting, manager selection and the investment committee process, in the right order and with clean handoffs. Use when someone asks for CIO-level help, a portfolio review, an IPS, an allocation or rebalancing decision, a manager decision or an IC pack, and it is not yet clear which sub-skill applies."
---

# CIO orchestrator

Routes chief investment officer requests to the right sub-skill and keeps the outputs consistent with each other. The policy comes first; everything downstream is measured against it.

Not financial, investment, tax or legal advice. Every output is a draft for the investment committee and its advisers to review.

## Sub-skills

| Skill | Use it for | Main output |
|---|---|---|
| `cio-investment-policy` | Objectives, return requirement, risk tolerance, liquidity, constraints, governance | IPS draft with a required-return calculation |
| `cio-asset-allocation` | Strategic and tactical weights, ranges, rebalancing, pacing for private assets | Allocation table, rebalancing trades |
| `cio-risk-budget` | How much risk each sleeve may take, tracking error, stress tests | Risk decomposition, breaches, budget-matched weights |
| `cio-manager-selection` | Sourcing, diligence and monitoring of external managers and funds | Scored manager file, fee analysis, watch list |
| `cio-ic-process` | Agendas, decision rules, IC memos, minutes, post-decision reviews | IC memo and decision record |

Related skills outside this role: `vc-orchestrator` for direct venture deals, `vc-cap-table-dilution` for ownership maths, `gulf-regulatory-routes` when a UAE structure or licence is involved.

## Routing rules

1. No written policy, or the policy is older than the last material change in liabilities, spending or governance: start with `cio-investment-policy`. Nothing else is decided against an absent policy.
2. Policy exists and the question is "how much in what": `cio-asset-allocation`, then `cio-risk-budget` to confirm the allocation fits the risk the policy allows.
3. Question is "who manages it": `cio-manager-selection`. It needs the sleeve's role, benchmark and risk budget from steps 1 and 2.
4. Anything that needs a decision by a committee: finish with `cio-ic-process`, which formats the recommendation, the dissent and the decision record.
5. Market move, drawdown or liquidity event: `cio-risk-budget` (stress and breach report) first, then `cio-asset-allocation` (rebalance or hold), then `cio-ic-process` if limits were breached.

## Standard sequence for a full portfolio review

1. Restate objectives and constraints from the IPS. Flag anything stale.
2. Run `required_return.py` (in `cio-investment-policy`) to confirm the return target still follows from spending, inflation and costs.
3. Compare current weights with policy ranges using `rebalance.py` (in `cio-asset-allocation`).
4. Decompose risk with `risk_budget.py` (in `cio-risk-budget`) and run the agreed stress scenarios.
5. Review managers on the watch list with `manager_stats.py` (in `cio-manager-selection`).
6. Write the IC pack with `cio-ic-process`: one recommendation per decision, the evidence behind it, what would change the view.

## Handoff contract

Each sub-skill hands over a short block the next one can use without re-asking:

```
HANDOFF
From: <skill>  To: <skill>  Date: <YYYY-MM-DD>
Facts used (with source and date):
Assumptions (labelled):
Numbers produced (script name and input file):
Open questions:
Decision needed and by whom:
```

## Standing rules

- Evidence tags on every material number: `[verified | claim | assumption | recomputed]` (verified = checked against a primary source we read; claim = stated by the counterparty; assumption = ours; recomputed = our own calculation from base inputs, with the formula shown), with source and as-of date.
- Use the scripts for arithmetic. Paste their output and keep the input JSON with the work.
- One recommendation per decision. If two options are close, say which you prefer and why.
- Prepare decisions; never execute trades, sign subscription documents or instruct custodians.
