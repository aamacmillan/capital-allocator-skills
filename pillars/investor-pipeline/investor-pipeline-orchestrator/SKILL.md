---
name: investor-pipeline-orchestrator
description: "Entry point for raising capital from investors (a startup round, a fund, or a co-investment): routes between investor-readiness diagnostic, pitch narrative, financial model check, investor ICP, sourcing and qualification, warm-intro mapping, outreach sequences (drafts only), CRM stages and follow-up cadence, data room, and conversion metrics. Use when someone is planning or running a raise and needs to know what to do next."
---

# Investor pipeline orchestrator

A raise is a sales process with a long cycle and a small number of large buyers. This pillar runs it as one: get ready, define who to target, build the list, get introduced, run the process to a deadline, and measure conversion every week.

Not financial, investment, tax or legal advice. Securities offerings are regulated; check with counsel what may be said to whom before any outreach. All outreach is drafted for a human to review and send. Nothing in this pillar sends messages.

## Sub-skills in order

| Phase | Skill | Output |
|---|---|---|
| 1. Ready? | `pipeline-investor-readiness` | Readiness score, gaps, go / fix-first call |
| 2. Story | `pipeline-pitch-narrative` | Narrative, deck outline, one-pager |
| 3. Numbers | `pipeline-financial-model-check` | Model flags (script), fixes before investors see it |
| 4. Who | `pipeline-investor-icp` | Investor profile, tiers, disqualifiers |
| 5. List | `pipeline-sourcing-and-qualification` | Qualified target list with fit scores |
| 6. Route in | `pipeline-warm-intro-mapping` | Intro paths ranked by strength |
| 7. Reach | `pipeline-outreach-sequences` | Draft intro requests, forwardable blurbs, follow-ups |
| 8. Run | `pipeline-crm-and-follow-up` | Stage definitions, cadence, weekly review |
| 9. Diligence | `pipeline-data-room` | Data room index and readiness checklist |
| 10. Measure | `pipeline-conversion-metrics` | Funnel, weighted pipeline, stale follow-ups (script) |

When terms arrive, hand over to `negotiation-orchestrator`. For instrument questions use `negotiation-safe-and-priced-rounds`; for UAE structure or licensing use `gulf-regulatory-routes`.

## Routing rules

1. No raise started: phases 1 to 3 first. Do not build lists for a company that is not ready; a weak first impression is hard to undo.
2. Ready but no list: phases 4 to 6.
3. Process running: phases 8 and 10 weekly, 7 for each new contact, 9 before first partner meetings.
4. Momentum stalls (coverage below 3x weighted, or no new first meetings in two weeks): rerun 10, then revisit 2 (story) and 4 (targeting) before adding volume.

## Process design defaults

- Prepare in four to six weeks; run outreach in tight batches so first meetings cluster within two to three weeks.
- Set a target close date and say so to investors who reach partner stage.
- Track every investor in the CRM from the first mention.
- Weekly 30-minute pipeline review using `funnel.py` output.

## Handoff block

```
HANDOFF  From: <skill>  To: <skill>  Date: <YYYY-MM-DD>
Raise: amount, instrument, target valuation or cap, close date
Status: stage counts, weighted pipeline, coverage
Decisions needed and by whom
Drafts awaiting human review (list)
```
