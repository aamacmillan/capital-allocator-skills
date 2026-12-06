# Worked example: Series A follow-on for a fictional seed investment

Fictional example. "Kestrel Grid" (fictional), the fund and every number are invented. Scenario probabilities are assumptions for illustration.

Input: `examples/follow-on-input.json`. Run: `python3 scripts/follow_on.py examples/follow-on-input.json`.

```
- Post-money: USD 60,000,000
- Ownership if we pass: 5.68% (from 8.00%)
- Contractual pro rata (ownership x round): USD 1,200,000
- Ownership if we invest: 7.68%
- Check needed to fully hold ownership (covers pool dilution too): USD 1,392,000
- Valuation step-up since entry: 3.60x
| Write-off | 40% | USD 0 | 0.00x |
| Modest sale | 35% | USD 1,260,000 | 1.05x |
| Strong sale | 20% | USD 4,200,000 | 3.50x |
| Outlier | 5% | USD 16,800,000 | 14.00x |
- Expected multiple on the follow-on: 1.77x
- Hurdle 3.00x: DOES NOT CLEAR
- Reserve ratio (expected follow-on / initial check): 0.97
```

## Reading it
- The fund's 8% falls to 5.7% if it passes: 25% new money and a 4% pool increase.
- At a 3.6x step-up and these scenarios, the follow-on dollars are expected to return 1.77x, below the 3.0x hurdle the fund uses for new seed cheques.
- The reserve plan assumed USD 1.2m for this company at Series A; the money is budgeted.

## Recommendation (draft)
Take a partial pro rata of USD 400k. Reason: the expected multiple does not clear the hurdle, but the lead has said in writing (email, 2026-11-25) that it wants every seed investor with pro rata rights to show support. USD 400k signals support at a third of the cost; the remaining USD 800k stays in reserves for the two portfolio companies whose metrics improved most since entry. Revisit at Series B with fresh scenarios.
