---
name: pipeline-sourcing-and-qualification
description: "Build and qualify the investor target list for a raise: sources (deal databases, announcements, portfolio founders, co-investor patterns, public filings), the qualification checklist, a fit score, and the rules for moving investors from identified to qualified. Use after the investor ICP is set and before any outreach, or to clean an existing list that mixes good and impossible targets."
---

# Investor sourcing and qualification

A qualified list is short and evidenced. Each name on it has passed the ICP filters with a source, and each has a score that sets the order of outreach.

Not financial, investment, tax or legal advice. Use public and properly licensed data sources only.

## Sources

- Recent round announcements in the sector and region (who led, who followed).
- Portfolio pages of investors who backed adjacent companies.
- Founders of companies one stage ahead: who funded them and would they introduce?
- Co-investor patterns: investors who repeatedly appear together.
- Public filings and registries where rounds are disclosed.
- Paid databases if licensed; record the database and date for each entry.

## Qualification checklist (all required for "qualified")

- [ ] Stage fit verified with a dated deal from the last 12 months
- [ ] Cheque size and role fit verified
- [ ] Sector or thesis fit evidenced
- [ ] No conflicting portfolio company (checked on a dated portfolio page)
- [ ] Can invest in the company's jurisdiction and structure (or flagged to ask)
- [ ] Fund in investment period (or flagged unknown)
- [ ] Named partner identified

## Fit score (0 to 100)

| Factor | Weight | 0 | 50 | 100 |
|---|---|---|---|---|
| Thesis fit | 30 | Generalist, no related deals | Some related deals | Clear thesis and 2 or more related deals |
| Lead capacity | 25 | Never leads | Leads sometimes | Leads at this stage regularly |
| Intro strength | 20 | No path | Second-degree path | Portfolio founder or trusted co-investor |
| Speed and process | 15 | Slow or unclear | Typical | Known for decisions within weeks |
| Value beyond money | 10 | None relevant | General | Specific to the company's next 18 months |

Score = sum of weight x level / 100. Intro strength comes from `pipeline-warm-intro-mapping`.

## Decision rules

- Unqualified investors never receive outreach. Qualify or drop.
- Order outreach by score within tier. Keep a few lower-scored Tier A investors in the first batch to test the story without risking the top names.
- Re-verify any entry older than 90 days.

## Output template

```
TARGET LIST: <company>, <date>
| Investor | Partner | Tier | Score | Thesis | Lead | Intro | Speed | Value | Evidence (source, date) | Status |
Counts by tier and score band
Entries flagged for verification
```

See [examples/qualification-worked-example.md](examples/qualification-worked-example.md).
