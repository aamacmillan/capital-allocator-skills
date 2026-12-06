# Worked example: checking a fictional company's seed model

Fictional example. The model in `examples/model-input.json` is synthetic: six actual months and six forecast months for an invented subscription software company.

Run: `python3 scripts/model_check.py examples/model-input.json`

```
- Runway at last three months' average burn: 30.3 months
- Burn multiple (last three months): 0.5
- CAC: USD 4,500; payback 8.4 months
- CMGR actual 6.0%, forecast 14.0%
## Flags
- 2026-12: gross margin moves +16% in one month
- 2027-03: cash does not bridge (model 4,114,537 vs implied 3,964,537)
- 2027-04: cash does not bridge (model 3,840,584 vs implied 3,990,584)
- forecast CMGR 14.0% is more than 1.5x the actual CMGR 6.0%
```

## Causes and fixes
1. **Gross margin jump (72% to 88%) in the first forecast month.** The model drops hosting costs from 28% to 12% of revenue on day one of the forecast. Fix: phase the hosting saving in over six months after the planned migration, or justify with a signed contract.
2. **Cash bridge break in March, reversing in April.** A USD 150k hard-coded number in the March cash cell. April's mismatch is the knock-on. Fix: replace the hard-code with the formula.
3. **Forecast growth 14% a month against 6% actual.** No driver explains the step. Fix: build revenue from pipeline and conversion; if the step comes from a new channel, show the channel's test results.
4. **Burn multiple 0.5 and payback 8.4 months** are computed on forecast months that inherit fixes 1 and 3, so they flatter the company. Recompute after the fixes before quoting either number to investors.

## After fixes (to do)
Re-run until no flags remain or each is justified in writing beside the assumption.
