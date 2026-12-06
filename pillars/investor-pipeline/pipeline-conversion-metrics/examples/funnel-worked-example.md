# Worked example: reading a fictional funnel

Fictional example. Input: `examples/pipeline.csv` and `examples/config.json`. Run: `python3 scripts/funnel.py examples/pipeline.csv --config examples/config.json`.

```
| Stage | Now at stage | Ever reached | Conversion from previous |
| identified | 1 | 14 | |
| qualified | 1 | 13 | 93% |
| intro_requested | 1 | 12 | 92% |
| first_meeting | 2 | 10 | 83% |
| partner_meeting | 1 | 6 | 60% |
| diligence | 1 | 4 | 67% |
| term_sheet | 1 | 2 | 50% |
| committed | 1 | 1 | 50% |
| closed | 0 | 0 | 0% |
| passed | 5 | | |
- Active investors: 9
- Weighted pipeline: 1,775,000
- Committed or closed: 100,000
- Coverage of target 4,000,000: 0.44x weighted
```

## Diagnosis
- Early conversion is healthy (83% of intros became first meetings): targeting and intro paths work.
- Coverage is 0.44x against a 3x planning rule. The pipeline is too small for a USD 4m round, even if Fund A signs.
- Two of the five passes came after partner meeting or diligence, both for traction.

## Changes for next week
1. Add 15 qualified Tier A and B investors from the ICP list (owner CFO).
2. Rework the traction slide around cohort retention before the next partner meetings.
3. Prepare a plan B: a USD 2.5m first close with Fund A as lead, if coverage is still below 1.5x by mid-December.
