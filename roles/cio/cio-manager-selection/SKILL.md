---
name: cio-manager-selection
description: "Source, diligence, select and monitor external managers and funds (public markets, hedge funds, private equity and venture funds): mandate definition, screening, quantitative track-record analysis with a deterministic statistics and fee-drag script, qualitative and operational due diligence, scoring, and watch-list rules. Use when choosing, reviewing or terminating a manager, or comparing funds for a sleeve."
---

# Manager selection and monitoring

Most of the value in manager selection comes from avoiding mistakes: style drift, hidden risk, weak operations, fees that consume the edge. This skill structures the work so a committee can see what was checked, what was found and what remains unknown.

Not financial, investment, tax or legal advice. Past performance does not predict future results.

## Inputs

- The sleeve's role, benchmark, risk budget and liquidity tolerance (from `cio-asset-allocation` and `cio-risk-budget`).
- Manager materials: DDQ, track record (monthly or quarterly returns, net and gross), holdings or exposures, fund documents, audited financials, service provider list.
- For private funds: fund-level cash flows, deal-level attribution, valuation policy.

## Workflow

1. **Mandate.** Write a one-page mandate: role, benchmark, expected tracking error, liquidity, fee ceiling, capacity needed, minimum track record.
2. **Screen.** Long list from databases, consultants and peers. Cut on hard criteria only (strategy, size, track record length, terms). Record why each was cut.
3. **Quantitative review.** Run `scripts/manager_stats.py` on net returns against the mandate benchmark. Look for: return explained by beta (alpha near zero with beta above 1), asymmetric capture (down capture above up capture), drawdowns deeper than the benchmark, short records (fewer than 36 monthly points are flagged). For private funds compare net IRR, TVPI and DPI against a vintage-matched peer set, and calculate a public market equivalent where index data is available.
   - Script exit codes: 1 when the report has warnings, 0 otherwise, 2 for input errors (one-line message on stderr).
4. **Fee analysis.** Use the fee block of the script for a first cut; then model the actual terms (hurdle, catch-up, high-water mark, crystallisation, clawback). State the share of gross return paid away.
5. **Qualitative diligence.** Use [references/manager-dd-checklist.md](references/manager-dd-checklist.md): people and incentives, process and repeatability, portfolio construction and risk, edge and capacity, alignment, terms.
6. **Operational due diligence.** Separate from the investment view, with veto power: custody and administration, valuation, cash controls, compliance, cybersecurity, key-person and business continuity.
7. **Score and recommend.** Score each area 1 to 5 with evidence; an ODD fail is a veto regardless of score. Write the recommendation with `cio-ic-process`.
8. **Monitor.** Quarterly: returns vs expectations, exposures vs mandate, team changes, assets under management, terms. Watch-list triggers below.

## Decision rules

- Operational due diligence fail: no investment, no exceptions.
- Alpha explained by a factor or beta exposure available more cheaply: do not pay active fees for it.
- Strategy capacity exceeded (assets growing faster than the opportunity set): reduce or exit.
- Watch-list triggers: departure of a key decision-maker; style drift beyond the mandate; drawdown more than 1.5 times the expected worst case; repeated late or restated reporting; a regulatory action. Two triggers in 12 months lead to a termination review.
- Termination follows a pre-agreed process; performance alone over less than a full market cycle is weak evidence.

## Output template

```
MANAGER RECOMMENDATION: <manager>, <strategy>, <date>
Mandate fit: role, benchmark, liquidity, fees
Track record (manager_stats.py): return, vol, max drawdown, beta, alpha, IR, capture
Fees: share of gross paid away; key terms
Qualitative scores (1-5) with evidence
ODD: pass / fail, findings
Risks and mitigants
Recommendation and size; monitoring triggers
Open questions
```

See [examples/manager-selection-worked-example.md](examples/manager-selection-worked-example.md).

## References

- ILPA Due Diligence Questionnaire and Principles (private funds): https://ilpa.org/
- AIMA due diligence questionnaires (hedge funds): https://www.aima.org/
- Kaplan and Schoar, "Private Equity Performance: Returns, Persistence, and Capital Flows", Journal of Finance (2005), on the public market equivalent.
