---
name: vc-sourcing
description: "Build and run a venture sourcing engine: thesis map, target company profile, channel mix (referrals, founders, angels, accelerators, inbound, outbound research), weekly pipeline review and conversion tracking, with outreach kept as drafts. Use when a fund or angel wants more or better deal flow in a thesis, or needs to audit where its best deals came from."
---

# Sourcing

Deal flow quality decides fund returns more than any later step, because a fund can only invest in what it sees. This skill turns a thesis into a target list and a repeatable weekly routine, and measures which channels produce investable deals.

Not financial, investment, tax or legal advice. Outreach is drafted for a human to send; nothing is sent automatically.

## Inputs

- Fund strategy: stage, cheque size, ownership target, sectors, geographies, exclusions.
- Current pipeline export (company, source, stage, dates) if one exists.
- Network map: partners' and scouts' strongest relationships.

## Workflow

1. **Thesis map.** For each thesis area write: the problem, the dated change that makes a solution possible now, the business models that could capture value, the signals that a company is early in this (hiring patterns, product launches, regulatory filings, open-source activity), and three to five existing companies as reference points.
2. **Target profile.** Stage, traction band, team signals, geography, round size and the ownership the fund needs. Write what disqualifies a company as clearly as what qualifies it.
3. **Channel plan.** Rank channels by historic hit rate where data exists: founder referrals from portfolio, co-investors, angels and operators, accelerators and university programmes, inbound, outbound research. Assign each partner one or two channels with a weekly quota of new qualified companies.
4. **Outbound research.** Build lists from public data (company registries, job boards, product directories, conference speaker lists, grant awards). Record the source for each company.
5. **First contact.** Draft a short, specific note: why this company, what the fund brings, a concrete ask. Use the drafting rules in `pipeline-outreach-sequences`. Drafts only.
6. **Weekly review (30 minutes).** New companies by channel, movement by stage, aging, decisions owed to founders. Every company in "screening" for more than 14 days gets a decision.
7. **Quarterly audit.** For every investment and every top-quartile pass, trace the original source. Shift time towards the channels that produced them.

## Metrics

- Qualified companies added per week, by channel and partner.
- Conversion: qualified to first meeting, to partner meeting, to term sheet, to investment. Use `pipeline-conversion-metrics` (`funnel.py`) on the CRM export; the stage names can be set in its config.
- Days to decision; share of founders who got a clear answer within the promised time.
- Proprietary share: deals where the fund led or was invited before a round was widely marketed.

## Decision rules

- A channel with no qualified deal in two quarters is cut or redesigned.
- Respond to every founder who reached the screening stage with a decision and one useful reason.
- Do not add companies to the pipeline without a recorded source; it makes the audit impossible.

## Output template

```
SOURCING PLAN <quarter>
Thesis areas (problem / why now / models / signals / reference companies)
Target profile and disqualifiers
Channel plan: | Channel | Owner | Weekly quota | Last-quarter hit rate |
Weekly review agenda
Metrics dashboard (funnel.py output)
```

See [examples/sourcing-worked-example.md](examples/sourcing-worked-example.md).
