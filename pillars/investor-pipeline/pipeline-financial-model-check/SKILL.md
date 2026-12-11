---
name: pipeline-financial-model-check
description: "Sanity-check a startup operating model before investors see it (or as an investor reviewing one): cash bridge, gross margin consistency, net burn and runway, burn multiple, CAC payback, and forecast growth against actual growth, using a deterministic script, plus a structural checklist and the fixes. Use before a raise, when a board reviews a reforecast, or when diligencing a company's projections."
---

# Financial model sanity check

Investors test a model by looking for the places where it breaks: cash that does not reconcile, margins that jump, growth that departs from history without a cause. This skill finds those places first.

Not financial, investment, tax or legal advice. The script uses an operating cash proxy (no working capital or capex); a full three-statement review needs an accountant.

## Inputs

- Monthly model: actual months flagged, then forecast. Revenue (MRR for subscription businesses), COGS, opex, financing, ending cash, customers, new customers, sales and marketing spend.
- Thresholds if the company's stage justifies different ones.

## Workflow

1. Convert the model's monthly rows to the JSON format in the script header (see `examples/model-input.json`).
2. Run `python3 scripts/model_check.py model.json`. Exit code 1 means at least one flag. Exit code 2 means the input file or a required field is missing or invalid (message on stderr).
3. For each flag, find the cause in the model and either fix it or write the justification next to the assumption.
4. Work through the structural checklist below; the script cannot see these.
5. Re-run until flags are resolved or justified. Attach the final output to the data room.

## What the script checks

| Check | Rule | Default threshold |
|---|---|---|
| Cash bridge | cash[t] = cash[t-1] + revenue - COGS - opex + financing | 1% tolerance |
| Revenue growth | Month-on-month growth | Flag above 15% |
| Gross margin | Month-to-month change | Flag above 10 points |
| Runway | Last cash / average net burn of last three months | Flag below 18 months |
| Burn multiple | Net burn / net new ARR over three months | Reported |
| CAC payback | CAC / (ARPA x gross margin) | Reported |
| Forecast vs actual growth | Forecast CMGR / actual CMGR | Flag above 1.5x |

## Structural checklist

- [ ] Revenue built from drivers (customers x price, or pipeline x conversion) rather than typed-in growth rates
- [ ] Hiring plan drives payroll; payroll includes employer costs
- [ ] Gross margin includes hosting, payment fees, support and implementation
- [ ] Working capital assumptions stated (collection days, prepayments)
- [ ] Taxes, VAT and corporate tax considered where they apply
- [ ] Downside case exists and shows runway at 50% of plan revenue growth
- [ ] Use of funds ties to the milestones in the deck
- [ ] Actuals reconcile to bank statements and management accounts

## Output template

```
MODEL CHECK: <company>, <date>
Script output (flags and metrics)
Causes and fixes for each flag
Structural checklist results
Downside case runway
Sign-off: flags resolved / justified (list)
```

See [examples/model-check-worked-example.md](examples/model-check-worked-example.md).
