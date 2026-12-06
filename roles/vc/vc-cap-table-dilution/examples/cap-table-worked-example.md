# Worked example: two founders, an operator co-founder, a SAFE, a note, seed and Series A

Fictional example. "Harbourline Analytics" (fictional) and all numbers are invented.

Input: `examples/multi-round.json`. Run: `python3 scripts/dilution.py examples/multi-round.json`.

## Key output

```
| Holder | Start | ... | Seed | Series A |
| Founder A | 56.25% | ... | 28.57% | 22.07% |
| Founder B | 43.75% | ... | 22.22% | 17.17% |
| Unissued option pool | | ... | 12.00% | 12.00% |
| Operator co-founder | | ... | 5.64% | 4.36% |
| Angel SAFE [Seed] | | ... | 9.11% | 7.04% |
| Bridge note [Seed] | | ... | 2.46% | 1.90% |
| Seed lead [Seed] | | ... | 16.67% | 12.88% |
| A lead [Series A] | | ... | | 20.00% |

Exit waterfall:            USD 15m          USD 60m           USD 250m
Founder A                  496,125 (3.3%)   15,050,111 (25.1%) 62,708,795 (25.1%)
Operator co-founder        98,000 (0.7%)    2,972,861 (5.0%)   12,386,922 (5.0%)
A lead [Series A]          10,000,000       13,636,364         56,818,182
Series converting:         none             Seed, Series A     Seed, Series A
Checks: every ownership column sums to 100%; every waterfall column sums to the exit value.
```

## Reading it

- The angel SAFE converted at USD 0.52 a share against a seed price of USD 0.95: the USD 6m cap was the binding term, worth about 45% off the round price.
- The seed pool top-up to 12% (created pre-money) cost the two founders about 4.9 points together at the seed (50.8% against 55.7% without the top-up, rerun with the pool removed); the seed investors' 20% was unaffected.
- At a USD 15m exit, the USD 14.0m preference stack (Series A USD 10m, seed USD 3m, converted SAFE and note USD 1.02m) takes almost everything. Founder A owns 22% and receives 3.3% of proceeds. Between roughly USD 15m and USD 30m, ownership percentages say little about proceeds.
- The operator co-founder's 10% grant becomes 4.4% after two rounds. A fees-for-equity negotiation should be priced on that figure (see `negotiation-cofounder-equity`).
