---
name: pipeline-crm-and-follow-up
description: "Set up and run the fundraising CRM: stage definitions with entry and exit criteria, required fields, follow-up cadence by stage, the weekly pipeline review, next-step discipline, and how to record passes and reasons. Use when starting a raise, when a CRM or spreadsheet has drifted out of date, or when follow-ups are being missed."
---

# CRM stages and follow-up cadence

A fundraising CRM is useful only if stages mean the same thing to everyone and every active row has a dated next step. This skill defines both and sets the cadence that keeps momentum.

Not financial, investment, tax or legal advice. Keep personal data in line with the data protection law that applies to you.

## Stages (default; the same names are used by `funnel.py`)

| Stage | Entry criterion | Exit criterion |
|---|---|---|
| identified | Named on the list | Passes ICP filters |
| qualified | All qualification checks done | Intro requested or cold note drafted |
| intro_requested | Ask sent to connector | Investor agrees to meet |
| first_meeting | First meeting held | Investor asks for a partner meeting or more data |
| partner_meeting | Meeting with the decision-maker or full partnership | Diligence requests or term sheet discussion |
| diligence | Data room access and active requests | Term sheet issued or pass |
| term_sheet | Term sheet received | Signed or declined |
| committed | Signed term sheet or written commitment | Funds received |
| closed | Funds received | |
| passed | Investor declined (record the furthest stage reached) | |

## Required fields

investor, partner, stage, furthest_stage, last_touch (date), next_step, next_step_date, expected_check, owner, source (intro path), pass_reason (when passed).

## Cadence (maximum days between touches before a row is stale)

identified 30, qualified 21, intro_requested 7, first_meeting 7, partner_meeting 5, diligence 3, term_sheet 2, committed 3. These are the defaults in `funnel.py`; change them in its config.

## Weekly review (30 minutes)

1. Run `funnel.py` on the CRM export.
2. Stale list first, latest stage first. Each stale row gets a next step and date or moves to passed.
3. Stage movements since last week; investors at partner meeting or later get a named owner and a plan.
4. Coverage: weighted pipeline against target. Below 3x: add qualified investors or revisit the story.
5. Record pass reasons in a consistent vocabulary: stage, sector, size, traction, team, valuation, conflict, timing, other.

## Decision rules

- No active row without a next step and a date.
- An investor silent for twice the stage cadence after two follow-ups moves to passed with reason "no response".
- Three or more passes with the same reason in two weeks: stop and fix the cause before new outreach.

## Output template

```
WEEKLY PIPELINE REVIEW <date>
Funnel table and coverage (funnel.py)
Stale follow-ups and actions
Movements and owners
Pass reasons this week (counts)
Decisions
```

See [examples/crm-worked-example.md](examples/crm-worked-example.md).
