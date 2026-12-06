---
name: pipeline-investor-icp
description: "Define the ideal investor profile for a raise: stage, cheque size and lead or follow role, thesis and sector fit, geography and structure constraints, fund cycle timing, portfolio conflicts, decision process and value beyond money, then tier the universe (A, B, C) with explicit disqualifiers. Use before building an investor list, or when a raise is producing meetings with investors who cannot or will not invest."
---

# Investor ICP

Most wasted fundraising time goes to investors who could never have invested: wrong stage, wrong cheque, a conflicting portfolio company, a fund at the end of its investment period. The ICP turns those facts into filters before outreach starts.

Not financial, investment, tax or legal advice.

## Inputs

- The raise: amount, instrument, whether a lead is needed, target close date.
- Company: sector, geography, entity and holding structure (some investors cannot invest in certain jurisdictions).
- What the company needs beyond money: hiring help, customer introductions, regulatory experience, follow-on capacity.

## Profile fields

| Field | Question | How to verify |
|---|---|---|
| Stage | Do they invest at this stage now? | Last 12 months of announced deals |
| Cheque and role | Does their typical cheque fit, and do they lead? | Deal announcements, fund size divided by portfolio count |
| Ownership target | Does this round give them the ownership they need? | Fund size and stated model |
| Thesis | Published thesis or repeated pattern in portfolio | Website, partner writing, portfolio |
| Geography and structure | Can they invest in this jurisdiction and entity type? | Ask early; check LP restrictions where public |
| Fund cycle | Is the fund in its investment period, with reserves? | Fund announcement dates; recent new investments |
| Conflicts | Do they back a competitor? | Portfolio page |
| Decision process | Who decides; how long it takes | Founders they backed |
| Value beyond money | Specific help this company needs | References from portfolio founders |

## Tiering

- **Tier A**: passes every filter, can lead, strong thesis fit, a credible intro path. Target 15 to 25.
- **Tier B**: passes filters, follow-on role or weaker fit. Target 30 to 50.
- **Tier C**: plausible but unverified; research before outreach.
- **Disqualified**: any hard filter fails (stage, cheque, conflict, jurisdiction, fund cycle). Record the reason.

## Decision rules

- No outreach to an investor whose stage, cheque or conflict status is unverified.
- If fewer than 15 Tier A investors exist, revisit the raise design (amount, instrument, lead requirement) before outreach.
- Prefer partners over firms: the ICP names the partner who covers the sector.

## Output template

```
INVESTOR ICP: <company>, <raise>, <date>
Profile (fields above, with the required values)
Hard filters and disqualifiers
Tier counts; Tier A list with partner names and evidence for each filter
Gaps: filters not yet verified
```

See [examples/icp-worked-example.md](examples/icp-worked-example.md).
