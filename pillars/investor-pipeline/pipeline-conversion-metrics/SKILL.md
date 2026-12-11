---
name: pipeline-conversion-metrics
description: "Measure a fundraising (or investor sourcing) funnel from a CRM export with a deterministic script: counts by stage, stage-to-stage conversion, weighted pipeline and coverage of the target, committed amount, and stale follow-ups ranked by stage, with diagnosis rules for where a process is leaking. Use for the weekly pipeline review, when a raise stalls, or to compare channels."
---

# Conversion metrics

Funnel numbers tell you where a raise is leaking: too few first meetings is a targeting or intro problem; first meetings that do not convert is a story problem; late-stage passes are usually traction, valuation or terms. The script makes the numbers consistent week to week.

Not financial, investment, tax or legal advice. Stage probabilities are planning assumptions.

## Inputs

CSV export with columns `investor, stage, furthest_stage, last_touch, expected_check, owner` (stages as defined in `pipeline-crm-and-follow-up`), and an optional config JSON with `target_raise`, `as_of`, custom `stages`, `probability` and `cadence_days`.

## Run

`python3 scripts/funnel.py pipeline.csv --config config.json [--json]`. Exit code 1 if any row fails to parse (unknown stage, bad date, furthest stage before current stage). Exit code 2 if the CSV or config file cannot be read or the config is not valid JSON.

## Metrics and formulas

- Reached(k): investors whose furthest stage is at or beyond stage k.
- Conversion into stage k: reached(k) / reached(k - 1).
- Weighted pipeline: sum over active investors of probability(stage) x expected cheque. Default probabilities and cadences are in the table below; replace them with your own history when you have it.
- Coverage: weighted pipeline / target raise.
- Stale: days since last touch above the stage cadence.

Default stage probabilities and cadences (from `DEFAULT_PROB` and `DEFAULT_CADENCE` in `scripts/funnel.py`):

| Stage | Probability to commit | Cadence (days between touches) |
|---|---|---|
| identified | 0.01 | 30 |
| qualified | 0.02 | 21 |
| intro_requested | 0.04 | 7 |
| first_meeting | 0.08 | 7 |
| partner_meeting | 0.20 | 5 |
| diligence | 0.35 | 3 |
| term_sheet | 0.70 | 2 |
| committed | 0.90 | 3 |
| closed | 1.0 | 90 |

These are planning assumptions: replace them with your own history. A config with custom `stages` replaces the defaults entirely, so every custom stage then needs its own probability and cadence.

## Diagnosis rules

| Symptom | Likely cause | Action |
|---|---|---|
| Qualified to first meeting below about 25% | Weak intro paths or poor targeting | Rework `pipeline-warm-intro-mapping`; check ICP filters |
| First meeting to partner meeting below about 30% | Story or traction does not land | Revisit `pipeline-pitch-narrative`; collect pass reasons |
| Late-stage passes cluster on one reason | Valuation, terms or a diligence finding | Address the reason before adding volume |
| Coverage below 3x weighted with two weeks to target close | Process will likely miss | Extend the timeline, resize the round, or add a bridge |
| Many stale rows | Owner capacity | Reassign; cut the bottom tier |

These thresholds are working rules of thumb for planning. Replace them with your own historical conversion once you have it.

## Output template

```
FUNNEL <date>
Script output
Diagnosis (symptom, cause, action)
Changes for next week
```

See [examples/funnel-worked-example.md](examples/funnel-worked-example.md).
