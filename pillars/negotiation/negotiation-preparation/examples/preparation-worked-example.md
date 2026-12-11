# Worked example: choosing between two fictional seed offers

Fictional example. Company, funds and numbers are invented.

Company: 9.0m common shares, 0.6m unissued options. Two offers for USD 6m.

Run: `python3 scripts/offer_compare.py examples/offers-input.json`

```
| Offer | Headline pre | Effective pre | Common after | Investor | Pool | Preference |
| Fund X: higher headline | USD 24,000,000 | USD 20,800,000 | 65.0% | 20.0% | 15.0% | 1.0x participating |
| Fund Y: cleaner terms | USD 21,000,000 | USD 19,520,000 | 67.8% | 22.2% | 10.0% | 1.0x non-participating |
Proceeds to existing common holders:
| Fund X | USD 10,705,882 | USD 42,000,000 | USD 152,941,176 |   (exits of 20m, 60m, 200m)
| Fund Y | USD 14,000,000 | USD 45,185,185 | USD 150,617,284 |
ZOPA on pre-money: exists between 18,000,000 and 22,000,000
Scorecard: Fund Y 7.20, Fund X 5.90
```

## Reading it
- Fund X's USD 24m headline is USD 20.8m after the 15% pre-money pool. Fund Y's USD 21m is USD 19.5m.
- With participation (capped at 3x), Fund X pays common holders USD 3.3m less at a USD 20m exit and USD 3.2m less at USD 60m. Fund X only pays more at very large exits (USD 2.3m more at USD 200m).
- The founders' walk-away on Fund Y's valuation is USD 18m; Fund Y's estimated walk-away is USD 22m. There is room to ask Fund Y for more.

## Plan (extract)
- Preferred package: Fund Y. Ask: pre-money USD 22m (top of the estimated ZOPA). Trade available: accept Fund Y's request for a board observer seat in exchange.
- Use Fund X's offer as the BATNA. Do not disclose its terms; disclose that a competing offer exists, which is true.
- Walk-away with Fund Y: USD 18m pre-money, 1x non-participating, pool no larger than 12%.

## Fee deal example

Fictional adviser fee proposals for the same raise, compared with:

```
python3 scripts/fee_deal_compare.py examples/fee-deals-input.json
```
